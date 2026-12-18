"""Paired evaluations on 140 old positives, 200 cosmetics, and 19 archived PICO frames."""
import argparse
import csv
import json
import os
from collections import Counter
from zipfile import ZipFile, ZIP_DEFLATED

import cv2
import yaml
from train_lighter_v10 import (EPOCHS, OUT, PT, RUN, RUNS, SHA, TEST, V9_RUN,
                               negative, sha)
from audit_makeup_v1 import THRESHOLDS
from report_lighter_v9 import REPLAY, MAP50, MAP, history, match, save_json

os.environ.setdefault("MPLBACKEND", "Agg")
WEIGHTS = {"v9":PT,"v10":RUN/"weights/best.pt"}
GROUPS = {"old":"原始","freeze":"Freeze","assgn2":"Assgn2","modern":"现代款"}
LABELS = {"all":"原有正样本",**GROUPS,"mixed":"正负合并"}
TAGS = [str(t) for t in THRESHOLDS]


def targets(path, shape):
    h,w=shape[:2]
    boxes=[]
    for line in dict.fromkeys((path.parents[1]/"labels"/(path.stem+".txt")).read_text().splitlines()):
        if not line.strip():
            continue
        cls,x,y,a,b=map(float,line.split())
        assert cls==0
        boxes.append([(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h])
    return boxes


def calibration():
    """Use validation positives only to select a recall-matched candidate threshold."""
    from benchmark_pico_yolo import server, samples, iou
    cfg=server.InferenceConfig("0",False,640,.05,.7,5)
    def predict(img):
        b=server.run_yolo_predict(model,img,"0",cfg)[0].boxes.data.cpu().tolist()
        return sorted(b,key=lambda box:-box[4])
    def run_split(s):
        result=[]
        for p in sorted((OUT/s/"images").glob("*.jpg")):
            img=cv2.imread(str(p))
            result.append(dict(name=p.name,targets=targets(p,img.shape),boxes=predict(img)))
        return result
    def score(results,t):
        c=Counter(tp=0,fp=0,fn=0,neg_triggered=0,neg_boxes=0,neg_total=0)
        for r in results:
            boxes=[b for b in r["boxes"] if b[4]>=t]
            if r["targets"]:
                c.update(match(r["targets"],boxes,iou))
            else:
                c.update(neg_total=1,neg_triggered=int(bool(boxes)),neg_boxes=len(boxes))
        return dict(threshold=t,**c)
    grid=[i/100 for i in range(5,29)]
    curves={}
    for version,path in WEIGHTS.items():
        model=server.load_detector(path,conf=cfg.conf,imgsz=640,iou=.7)
        server.warmup_model(model,cfg,"0")
        data=run_split("valid")
        curves[version]=[score(data,t) for t in grid]
        print(version,curves[version][-1])
    baseline=curves["v9"][-1]["tp"]
    chosen=next((r for r in reversed(curves["v10"]) if r["tp"]>=baseline),curves["v10"][0])
    print("Selected using validation only",chosen)
    t=chosen["threshold"]
    held=run_split("test")
    score_test=score(held,t)
    replay=[]
    for meta,_,img in samples(REPLAY):
        boxes=[b for b in predict(img) if b[4]>=t]
        hits=[iou(b,meta["target"])>.45 for b in boxes]
        replay.append(dict(id=meta["id"],any_hit=any(hits),top1=hits[0] if hits else False))
    score_test.update(replay_hits=sum(r["any_hit"] for r in replay),
                      replay_top1=sum(r["top1"] for r in replay))
    print("Test after selection",score_test)
    save_json(RUN/"calibration.json",dict(validation=curves,chosen=chosen,test=score_test,replay=replay))


def compare():
    from benchmark_pico_yolo import samples, server, iou
    frames = list(samples(REPLAY))
    cfg = server.InferenceConfig("0",False,640,.28,.7,5)
    groups = {name.split("/")[-1]:s for s in GROUPS
              for name in (OUT/f"{s}_test.txt").read_text().splitlines() if name}
    assert len(groups)==140
    summary = dict(config=vars(cfg),match_iou=.45,models={})
    old = json.loads((V9_RUN/"runtime_metrics.json").read_bytes())["models"]["v9"]
    for name,weight in WEIGHTS.items():
        model=server.load_detector(weight,conf=cfg.conf,imgsz=cfg.imgsz,iou=cfg.iou)
        server.warmup_model(model,cfg,"0")
        assert model.predictor.device.type=="cuda" and not model.predictor.model.fp16

        def predict(image):
            result=server.run_yolo_predict(model,image,"0",cfg)[0]
            return sorted(result.boxes.data.cpu().tolist(),key=lambda b:-b[4])

        counts={t:{s:Counter() for s in (*GROUPS,"all","pico")} for t in TAGS}
        preds=[]
        for filename,group in groups.items():
            path=OUT/"test/images"/filename
            img=cv2.imread(str(path))
            truth=targets(path,img.shape)
            assert truth
            boxes=predict(img)
            preds.append(dict(image=filename,subset=group,targets=truth,detections=boxes))
            for t,totals in counts.items():
                c=match(truth,[b for b in boxes if b[4]>=float(t)],iou)
                totals[group].update(c)
                totals["all"].update(c)
                if "pico" in filename.lower():
                    totals["pico"].update(c)
        save_json(RUN/f"positive_{name}.json",preds)
        cosmetics=[]
        for i in TEST:
            path=negative("test",i)
            assert not (OUT/"test/labels"/(path.stem+".txt")).read_bytes()
            cosmetics.append(dict(id=i,image=path.name,detections=predict(cv2.imread(str(path)))))
        save_json(RUN/f"negative_{name}.json",cosmetics)
        replay=[]
        for meta,_,img in frames:
            boxes=predict(img)
            conf=[b[4] if iou(b,meta["target"])>.45 else 0 for b in boxes]
            replay.append(dict(**meta, detections=boxes, any_conf=max(conf,default=0),
                               top1_conf=conf[0] if conf else 0))
        per_threshold={}
        for t in TAGS:
            nums = [sum(b[4]>=float(t) for b in r["detections"]) for r in cosmetics]
            neg=dict(images=len(nums),triggered=sum(n>0 for n in nums),boxes=sum(nums))
            pos=counts[t]["all"]
            assert pos["tp"]+pos["fn"]==179
            live=dict(frames=len(replay),any_hit=sum(h["any_conf"]>=float(t) for h in replay),
                      top1=sum(h["top1_conf"]>=float(t) for h in replay))
            per_threshold[t]=dict(positives=counts[t],negatives=neg,replay=live,
                recall=pos["tp"]/(pos["tp"]+pos["fn"]),
                mixed_precision=pos["tp"]/(pos["tp"]+pos["fp"]+neg["boxes"]))
            print(name,t,"positive",pos,"neg",neg,"replay",live,flush=True)
            if name=="v9":
                print("V9 reproducibility",all(old["counts"][t]["all"][k]==v for k,v in pos.items()),
                      old["replay"][t]==live)
        summary["models"][name]=dict(sha256=sha(weight),metrics=per_threshold,frames=replay)
        del model
    save_json(RUN/"runtime_metrics.json",summary)


def evaluate():
    import train_lighter_v5 as workflow
    config=yaml.safe_load((OUT/"data.yaml").read_bytes())
    for s in LABELS:
        source={"all":"test_pos.txt","mixed":"test/images"}.get(s,f"{s}_test.txt")
        (OUT/f"{s}_eval.yaml").write_text(yaml.safe_dump(dict(config,test=source)),encoding="utf-8")
    workflow.BASE,workflow.OUT,workflow.RUN = PT,OUT,RUN
    workflow.BASE_LABEL,workflow.NEW_LABEL = WEIGHTS
    workflow.EVAL_SUBSETS=tuple(LABELS)
    workflow.evaluate()


def draw(stats, histories):
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.family":"Microsoft YaHei","font.size":11,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.spines.left":False,"axes.spines.bottom":False,
                         "axes.titleweight":"bold","axes.titlepad":14,"axes.unicode_minus":False})
    colors=["#2563eb","#d65b14"]
    fig,axes=plt.subplots(1,3,figsize=(14.4,5.5),gridspec_kw={"width_ratios":[1,1,1]})
    fig.suptitle("V9 与 V10   /   降低化妆品误报对真实打火机识别的影响",ha="left",x=.04,y=.96,
                 weight="bold",fontsize=18)
    titles=["化妆品误报图数   ↓  共 200 张","真实打火机命中数   ↑  共 179 个","PICO 目标命中帧数   ↑  共 19 帧"]
    for idx,(name,color) in enumerate(zip(WEIGHTS,colors)):
        fig.text(.825+idx*.085,.91,"●  "+name.upper(),fontsize=14,weight="bold",color=color)
        vs=stats[name]["metrics"]
        values=[[v["negatives"]["triggered"] for v in vs.values()],
                [v["positives"]["all"]["tp"] for v in vs.values()],
                [v["replay"]["any_hit"] for v in vs.values()]]
        for ax,counts in zip(axes,values):
            b=ax.bar(np.arange(3)+(idx-.5)*.38,counts,.355,color=color)
            ax.bar_label(b,padding=3,color=color,size=12,weight="bold")
    for ax,top,title in zip(axes,[110,191,20],titles):
        ax.set(xticks=range(3),xticklabels=["0.28","0.399","0.50"],ylim=(0,top),xlabel="置信度阈值")
        ax.set_title(title,loc="left",size=13)
        ax.tick_params(length=0,pad=7)
        ax.grid(axis="y",color="#e1e6ec")
        ax.set_axisbelow(True)
    axes[2].set_yticks(range(0,21,5))
    fig.text(.04,.04,"逐图推理  ·  640 输入  ·  最多 5 框  ·  匹配 IoU > 0.45  ·  PICO 回放按任一候选命中指定目标统计，未测三维跟随。",color="#425469")
    fig.subplots_adjust(left=.055,right=.985,top=.742,bottom=.218,wspace=.23)
    fig.savefig(RUN/"v9_vs_v10.png",dpi=140)
    plt.close(fig)
    fig,axes=plt.subplots(2,5,figsize=(17,7))
    for ax,key in zip(axes.flat,list(histories["v10"][0])[2:12]):
        for (name,rows),color in zip(histories.items(),colors):
            ax.plot([r["epoch"] for r in rows],[r[key] for r in rows],label=name.upper(),color=color)
        ax.set_title(key,fontsize=11)
        ax.grid(alpha=.23)
    axes[0,0].legend()
    fig.suptitle("逐轮训练曲线   /   V10 增加了负样本，两次验证集构成不同",size=16)
    fig.tight_layout()
    fig.savefig(RUN/"training_v9_vs_v10.png",dpi=140)
    plt.close(fig)


def report():
    stats = json.loads((RUN/"runtime_metrics.json").read_bytes())["models"]
    metrics = json.loads((RUN/"comparison_metrics.json").read_bytes())
    histories = {"v9":history(V9_RUN/"results.csv"), "v10":history(RUN/"results.csv")}
    assert all(sha(weight)==stats[v]["sha256"] for v,weight in WEIGHTS.items())
    best = max(histories["v10"],key=lambda r:r[MAP])
    draw(stats,histories)
    tune=json.loads((RUN/"calibration.json").read_bytes())
    selected=tune["test"]
    group0=[stats[v]["metrics"]["0.28"] for v in WEIGHTS]
    def read_detections(v):
        return json.loads((RUN/f"negative_{v}.json").read_bytes())
    a9,a10=map(read_detections,WEIGHTS)
    with (RUN/"negative_comparison.csv").open("w",newline="",encoding="utf-8-sig") as stream:
        writer=csv.writer(stream)
        writer.writerow(["id","image","v9_max_at_or_above_028","v10_max_at_or_above_028",
                         *[f"{v}_boxes_{t}" for t in TAGS for v in WEIGHTS]])
        for left,right in zip(a9,a10,strict=True):
            assert left["image"]==right["image"]
            scores=[[b[4] for b in r["detections"]] for r in (left,right)]
            writer.writerow([left["id"],left["image"],*[max(s,default="") for s in scores],
                             *[sum(x>=float(t) for x in s) for t in TAGS for s in scores]])
    lines=["# V10 化妆品负样本训练与 V9 对照", "",
           "本次使用 V9 最佳权重继续全层训练 20 轮，项目默认仍为 V9。输入 640，AdamW，初始学习率 0.0001，batch 16，seed 42。",
           "训练图 1,199 张，其中原有正样本 1,099 张，新增困难负样本 100 张。验证图 271 张，其中 30 张为负样本。测试图 340 张。",
           f"验证集 mAP50–95 峰值为 {best[MAP]:.2%}，出现在第 {best['epoch']:.0f} 轮。以下使用训练器保存的 best.pt。",
           "", "![同图对照](v9_vs_v10.png)", "",
           "## 使用项目的定位服务推理参数","",
           "两版均使用 CUDA FP32 逐张推理，640 输入，IoU 参数 0.7，最多 5 框，筛选门槛为 0.28、0.399、0.50。按分数从高到低匹配标注，匹配 IoU > 0.45。",
           "负样本出现任意打火机框就计为一张误报图，同图多框在误报框数中分开统计。正样本组共 140 张、179 个目标。混合精确率取决于本次测试的正负构成。",
           "", "| 版本 | 阈值 | 误报图 / 200 | 误报图比例 | 误报框 | 正样本命中 / 误检 / 漏检 | 召回率 | 混合精确率 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    counts=lambda x: " / ".join(str(x[k]) for k in ("tp","fp","fn"))
    for t in TAGS:
        for v in WEIGHTS:
            c=stats[v]["metrics"][t]
            n=c["negatives"]
            lines.append(f"| {v} | {t} | {n['triggered']} | {n['triggered']/n['images']:.1%} | {n['boxes']} | "
                         f"{counts(c['positives']['all'])} | {c['recall']:.2%} | {c['mixed_precision']:.2%} |")
    lines+=["","### 在 0.28 阈值下的变化","",
            "在 200 张化妆品测试图中，V10 消除了 V9 的 68 张误报，仍有 17 张两版都误报，另外新增了 1 张。"
            "模型在有打火机画面上的误检框仍为 11 个，且漏检增加 12 个。净增加的漏检主要出现在 Freeze 组。",
            "","| 正样本来源 | V9 命中 / 误检 / 漏检 | V10 命中 / 误检 / 漏检 |","|---|---:|---:|"]
    for s,label in GROUPS.items():
        lines.append(f"| {label} | {counts(group0[0]['positives'][s])} | {counts(group0[1]['positives'][s])} |")
    lines+=["","## PICO 两组历史记录","",
            "原始组中有 14 张 PICO 方图。桌面回放另取同一段历史拍摄的 19 帧，按 JPEG 90 编解码，只计笔记本前指定实物的命中，位置为近似标注。真实锁定还需连续帧及双目深度确认。",
            "","| 版本 | 阈值 | PICO 旧图命中 / 误检 / 漏检 | 桌面任意框命中 | 桌面最高分框命中 |",
            "|---|---:|---:|---:|---:|"]
    for t in TAGS:
        for v in WEIGHTS:
            c=stats[v]["metrics"][t]
            h=c["replay"]
            lines.append(f"| {v} | {t} | {counts(c['positives']['pico'])} | {h['any_hit']}/19 | {h['top1']}/19 |")
    lines+=["","## 只用验证集选择候选阈值","",
            "对 V10 以 0.01 步长扫描 0.05 至 0.28，选出验证集召回率至少达到 V9 在 0.28 下水平的最高阈值。"
            f"选中 {selected['threshold']:.2f}，两版均命中 271/324 个验证目标。",
            f"将该阈值用于测试时，V10 命中 {selected['tp']}/179 个真实目标，另有 {selected['fp']} 个误检框。"
            f"化妆品误报图为 {selected['neg_triggered']}/200，PICO 指定目标命中 {selected['replay_hits']}/19 帧。"
            "调低分数门槛只能找回部分召回率。当前项目继续使用 V9，未改置信度或跟随代码。",
            "","## 批量验证曲线","",
            "mAP 通过批量 val 从 0.001 起计算。批处理和逐张推理的缩放、匹配方法有差异。各组分别计算，不能直接对组间 mAP 求平均。",
            "","| 测试组 | V9 mAP50 | V10 mAP50 | V9 mAP50–95 | V10 mAP50–95 | 变化（百分点） |",
            "|---|---:|---:|---:|---:|---:|"]
    for s,label in LABELS.items():
        a,b=[metrics[f"{s}_{v}"] for v in WEIGHTS]
        lines.append(f"| {label} | {a[MAP50]:.2%} | {b[MAP50]:.2%} | {a[MAP]:.2%} | {b[MAP]:.2%} | {(b[MAP]-a[MAP])*100:+.2f} |")
    lines+=["","![逐轮记录](training_v9_vs_v10.png)","",
            "## 数据来源与限制","",
            "新增图片来自 first work 的 [makeup products detection v1](https://universe.roboflow.com/first-work-nnlbg/makeup-products-detection/dataset/1)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原压缩包未改动。新增图片沿用原像素，另用空标签表示无目标，只有 lighter 一个检测类。",
            "共扫描 5,006 张导出图，对应 2,086 组文件名。训练按原图分组，选 V9 高分误报，并以感知哈希、局部特征匹配和缩略图检查减少相似画面。原测试组 209 张去掉 9 张重复或相近视角，剩余 200 张作为负样本测试。原始 209 张中 V9 在 0.28 阈值下有 87 张出框。",
            "未发现入选负样本中含有目标款打火机，缩略图复核仍可能漏掉小目标。训练和测试可能有相同产品或背景，化妆品误报比例只适用于本测试组。V9 的现代款标注含半自动框。结果不能直接推算日常环境的误报率。",
            "","## 权重校验",""]
    lines += [f"- {v}  `{info['sha256']}`" for v,info in stats.items()]
    (RUN/"TRAINING_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    bundle=RUNS/"lighter_v10_results_and_curves.zip"
    with ZipFile(bundle,"w",ZIP_DEFLATED) as archive:
        for p in [*RUN.iterdir(),WEIGHTS["v10"]]:
            if p.is_file() and p.suffix in (".png",".json",".md",".pt",".csv",".yaml"):
                archive.write(p,p.relative_to(RUN))
        for p in (OUT/"manifest.csv",OUT/"makeup_README.dataset.txt",OUT/"makeup_README.roboflow.txt"):
            archive.write(p,p.name)
    with ZipFile(bundle) as z:
        assert z.testzip() is None
    extra=RUNS/"makeup_v1_negatives_330.zip"
    with ZipFile(extra,"w",ZIP_DEFLATED) as z:
        for f in (OUT/"manifest.csv",OUT/"makeup_README.dataset.txt",OUT/"makeup_README.roboflow.txt"):
            z.write(f,f.name)
        for s in ("train","valid","test"):
            for kind in ("images","labels"):
                for f in (OUT/s/kind).glob("makeup_neg_*"):
                    z.write(f,f.relative_to(OUT))
        z.writestr("README.md", "# 化妆品负样本补充包\n\n训练 100 张、验证 30 张、测试 200 张。"
                   "空 txt 表示图片里没有打火机。请与单类 lighter 正样本配合使用，不能单独训练。"
                   "图片来自 first work 的 makeup products detection v1，CC BY 4.0，"
                   "原图保留，文件重命名，标签改为空。详见 manifest.csv 和随附来源文件。")
    with ZipFile(extra) as z:
        assert z.testzip() is None and sum(n.endswith(".jpg") for n in z.namelist())==330
    print(bundle)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode",choices=["compare","evaluate","calibration","report"])
    step=ap.parse_args().mode
    assert sha(PT)==SHA
    assert len(history(RUN/"results.csv"))==EPOCHS and (RUN/"data_preparation.json").is_file()
    globals()[step]()
