"""Evaluate V6 and V9 on the same holdouts and replay archived PICO frames."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import train_lighter_v5 as workflow
from train_lighter_v9 import ROOT, OUT, RUN, RUNS, V6, V6_HASH, SUBSETS, EPOCHS, digest

os.environ.setdefault("YOLO_OFFLINE", "true")
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".codex-tmp"))
os.environ.setdefault("MPLBACKEND", "Agg")
WEIGHTS = {"v6": V6, "v9": RUN / "weights/best.pt"}
REPLAY = ROOT / "outputs/pico-yolo-v9-plan-20261214/historical-replay.json"
SPLITS = ("all", *SUBSETS)
COLORS = ("#2462AE", "#D65B14")
THRESHOLDS = (.28, .399, .50)


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def evaluate():
    # Use the same split evaluator, curves and confusion matrix settings as V6.
    (OUT / "all_eval.yaml").write_bytes((OUT / "data.yaml").read_bytes())
    workflow.BASE, workflow.RUN, workflow.OUT = V6, RUN, OUT
    workflow.BASE_LABEL, workflow.NEW_LABEL = WEIGHTS
    workflow.EVAL_SUBSETS = SPLITS
    workflow.evaluate()


def targets(path, shape):
    h, w = shape[:2]
    rows = (OUT / "test/labels" / (path.stem + ".txt")).read_text().splitlines()
    boxes = []
    for line in dict.fromkeys(rows):
        if not line.strip():
            continue
        cls, x, y, a, b = map(float, line.split())
        assert cls == 0
        boxes.append([(x-a/2)*w, (y-b/2)*h, (x+a/2)*w, (y+b/2)*h])
    return boxes


def match(truth, predictions, iou):
    remaining = list(truth)
    tp = 0
    for box in predictions:
        if not remaining:
            break
        best = max(remaining, key=lambda t: iou(box, t))
        if iou(box, best) > .45:
            tp += 1
            remaining.remove(best)
    return Counter(images=1, tp=tp, fp=len(predictions)-tp, fn=len(remaining))


def deployed():
    import cv2
    from benchmark_pico_yolo import samples, server, iou
    cfg = server.InferenceConfig("0", False, 640, .28, .7, 5)
    frames = list(samples(REPLAY))
    groups = {Path(line).name: s for s in SUBSETS for line in
              (OUT / f"{s}_test.txt").read_text().splitlines() if line}
    result = dict(config=vars(cfg), iou_match=.45, models={})
    for version, weight in WEIGHTS.items():
        model = server.load_detector(weight, conf=cfg.conf, imgsz=cfg.imgsz, iou=cfg.iou)
        server.warmup_model(model, cfg, "0")

        def predict(image):
            boxes = server.run_yolo_predict(model, image, "0", cfg)[0].boxes.data.cpu().tolist()
            return sorted(boxes, key=lambda box: -box[4])

        counts = {str(t): {s: Counter() for s in (*SPLITS, "pico")} for t in THRESHOLDS}
        details = []
        for name, subset in groups.items():
            path = OUT / "test/images" / name
            image = cv2.imread(str(path))
            truth = targets(path, image.shape)
            boxes = predict(image)
            details.append(dict(image=name, subset=subset, targets=truth, detections=boxes))
            for t in THRESHOLDS:
                delta = match(truth, [b for b in boxes if b[4] >= t], iou)
                scores = counts[str(t)]
                scores["all"].update(delta)
                scores[subset].update(delta)
                if "pico" in name.lower():
                    scores["pico"].update(delta)
        for scores in counts.values():
            for score in scores.values():
                tp = score["tp"]
                score["precision"] = tp / max(1, tp+score["fp"])
                score["recall"] = tp / max(1, tp+score["fn"])
        save_json(RUN / f"test_detections_{version}.json", details)
        hits = []
        for meta, _, image in frames:
            boxes = predict(image)
            conf = [b[4] if iou(b, meta["target"]) > .45 else 0 for b in boxes]
            hits.append(dict(**meta, detections=boxes, any_conf=max(conf, default=0),
                             top1_conf=conf[0] if conf else 0))
        replay = {str(t): dict(frames=len(hits), any_hit=sum(h["any_conf"] >= t for h in hits),
                               top1=sum(h["top1_conf"] >= t for h in hits)) for t in THRESHOLDS}
        result["models"][version] = dict(sha256=digest(weight), counts=counts, replay=replay, frames=hits)
        print(version, counts["0.28"]["all"], counts["0.28"]["pico"], replay, flush=True)
        del model
    save_json(RUN / "runtime_metrics.json", result)


def history(path):
    with path.open(encoding="utf-8-sig") as f:
        return [{k.strip(): float(v) for k, v in r.items()} for r in csv.DictReader(f)]


def smoke():
    """Run the active default model over a private loopback connection only."""
    from benchmark_pico_yolo import samples, loopback, server, measure
    import debug_lighter, debug_lighter_webcam, pose_bridge, detect_webcam, verify_lighter_model
    weights = server.WEIGHTS_PATH
    assert weights == pose_bridge.WEIGHTS_PATH == debug_lighter.DEFAULT == debug_lighter_webcam.DEFAULT
    assert weights == detect_webcam.WEIGHTS_PATH == verify_lighter_model.WEIGHTS
    assert digest(weights) == digest(WEIGHTS["v9"])
    cfg = server.InferenceConfig("0", False, server.DEFAULT_IMGSZ, server.DEFAULT_CANDIDATE_CONF,
                                 server.DEFAULT_IOU, server.DEFAULT_MAX_DETECTIONS)
    data = list(samples(REPLAY))
    model, device = server.load_model(cfg)
    server.warmup_model(model, cfg, device)
    graph = server.enable_cuda_graph(model, device)
    results = dict(weights=weights.name, sha256=digest(weights), config=vars(cfg), cuda_graph=graph,
                   timings={}, predictions={})
    measure("deployed", model, device, cfg, data, 2, [], results)
    rows = []
    loopback(model, device, cfg, data, 2, rows, results)
    results["responses"] = len(rows)
    results["responses_with_boxes"] = sum(r[-1] > 0 for r in rows)
    assert results["responses_with_boxes"] > 0
    save_json(RUN/"deployment_check.json", results)
    print("Verified", weights.name, len(rows), "PICF replies", results["timings"]["deployed"])


LABELS = dict(all="全部", old="原始", freeze="Freeze", assgn2="Assgn2", modern="新增现代款")
MAP = "metrics/mAP50-95(B)"
MAP50 = "metrics/mAP50(B)"


def plot(metrics, runtime, histories):
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.family": "Microsoft YaHei", "axes.unicode_minus": False,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.spines.bottom": False,
                         "axes.titleweight": "bold", "axes.titlepad": 13, "font.size": 11})
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.3), gridspec_kw={"width_ratios":[1.45, 1]})
    fig.suptitle("YOLO26n   /   V6 与 V9 同图对比", x=.045, y=.97, ha="left", size=20, weight="bold")
    for i, (name, color) in enumerate(zip(WEIGHTS, COLORS)):
        fig.text(.79 + .095*i, .925, "●  " + name.upper(), color=color, weight="bold", size=14)
        ap = [100*metrics[f"{s}_{name}"][MAP] for s in SPLITS]
        replay = runtime[name]["replay"]
        hits = [replay["0.28"]["any_hit"], replay["0.5"]["any_hit"], replay["0.5"]["top1"]]
        for ax, values, fmt in zip(axes, (ap, hits), ("%.1f", "%d")):
            bars = ax.bar(np.arange(len(values)) + (i-.5)*.38, values, .36, color=color, label=name)
            ax.bar_label(bars, fmt=fmt, padding=3, size=10, color=color, weight="bold")
    n = runtime["v6"]["replay"]["0.28"]["frames"]
    counts = runtime["v6"]["counts"]["0.28"]
    axes[0].set(xticks=range(len(SPLITS)), xticklabels=[f"{LABELS[s]}\n{counts[s]['images']} 张" for s in SPLITS],
                ylim=(0, 102), yticks=range(0,101,20))
    axes[0].set_title("测试集   /   mAP50–95  (%)", loc="left")
    axes[1].set(xticks=range(3), xticklabels=["有候选命中\n≥ 0.28", "有候选命中\n≥ 0.50", "最高分框命中\n≥ 0.50"],
                ylim=(0, n+1), yticks=range(0,n+2,5))
    axes[1].set_title(f"PICO 历史回放   /   命中帧数（共 {n} 帧）", loc="left")
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dde4ed")
        ax.tick_params(length=0, pad=8)
    fig.text(.045, .04, "新增组使用半自动标注。回放仅检查同一段桌面画面中的指定打火机，匹配 IoU > 0.45，未测三维跟随。", color="#465668")
    fig.subplots_adjust(left=.065, right=.98, bottom=.22, top=.76, wspace=.16)
    fig.savefig(RUN/"v6_vs_v9.png", dpi=145)
    plt.close(fig)

    fig, axes = plt.subplots(2, 5, figsize=(18, 8))
    for ax, key in zip(axes.flat, list(histories["v9"][0])[2:12]):
        for (ver, rows), color in zip(histories.items(), COLORS):
            ax.plot([r["epoch"] for r in rows], [r[key] for r in rows], label=ver, color=color, lw=1.8)
        ax.set_title(key, fontsize=11)
        ax.grid(alpha=.2)
    axes[0, 0].legend()
    fig.suptitle("V6 与 V9 逐轮曲线   /   训练集、验证集构成不同，部署效果请看同图测试", size=17)
    fig.tight_layout()
    fig.savefig(RUN/"training_v6_vs_v9.png", dpi=135)
    plt.close(fig)


def replay_examples(runtime):
    """Illustrate rank changes without treating secondary objects as false positives."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from benchmark_pico_yolo import samples, iou
    images = {meta["id"]: img for meta, _, img in samples(REPLAY)}
    frames = (269, 271, 274, 294)
    fig, axes = plt.subplots(len(frames), 2, figsize=(11, 12))
    fig.suptitle("PICO 桌面回放   /   指定笔记本前的蓝色花纹打火机", y=.988, size=17, weight="bold")
    fig.text(.5, .95, "白色虚线圈出指定目标区域。彩色框为模型候选，编号按置信度排序。画面仅展示桌面局部。",
             ha="center", size=11, color="#49596C")
    for col, (version, info) in enumerate(runtime.items()):
        by_id = {h["id"]: h for h in info["frames"]}
        for row, idx in enumerate(frames):
            f = by_id[idx]
            ax = axes[row, col]
            ax.imshow(images[idx][:,:,::-1])
            x, y, r, b = f["target"]
            ax.add_patch(Rectangle((x-6, y-6), r-x+12, b-y+12, ec="white", fill=False, lw=1.5, ls="--"))
            rank = None
            for order, box in enumerate(f["detections"], 1):
                x, y, r, b, conf, _ = box
                hit = iou(box, f["target"]) > .45
                if hit and rank is None:
                    rank = order
                color = "#18E6B4" if hit else "#FFC14D"
                ax.add_patch(Rectangle((x, y), r-x, b-y, ec=color, fill=False, lw=2))
                ax.text(x, y-6, f"#{order}   {conf:.2f}", color=color, fontsize=10,
                        bbox=dict(boxstyle="round,pad=0.2", fc="#101B26", ec="none"))
            state = "未命中指定目标" if rank is None else f"指定目标排名第 {rank}"
            ax.set_title(f"{version.upper()}    帧 {idx}    /    {state}", color=COLORS[col], loc="left", fontsize=12, pad=6)
            ax.set(xlim=(0,435), ylim=(421,215))
            ax.axis("off")
    fig.subplots_adjust(left=.03, right=.97, top=.91, bottom=.036, hspace=.20, wspace=.04)
    fig.text(.5, .012, "4 个对照示例   ·   置信度下限 0.28   ·   其他位置的候选未逐一核实类别   ·   不代表全部 19 帧的分布",
             ha="center", color="#49596C", size=10)
    fig.savefig(RUN/"pico_examples.png", dpi=130)
    plt.close(fig)


def report():
    metrics = json.loads((RUN/"comparison_metrics.json").read_bytes())
    runtime = json.loads((RUN/"runtime_metrics.json").read_bytes())["models"]
    histories = {version: history(path.parents[1]/"results.csv") for version, path in WEIGHTS.items()}
    for name, weight in WEIGHTS.items():
        assert runtime[name]["sha256"] == digest(weight)
    plot(metrics, runtime, histories)
    replay_examples(runtime)
    best = max(histories["v9"], key=lambda r:r[MAP])
    rows = ["# YOLO26n 打火机检测 · V9", "",
            "从 V6 最佳权重开始全层微调 35 轮。输入 640，AdamW 初始学习率 0.0002，batch 16，seed 42。",
            "训练集含 653 张 V6 旧图、377 张筛选照片和 69 张抽样视频帧，共 1099 张。验证 241 张，测试 140 张。",
             "未确认的空标签没有加入训练。新增标签经过模型辅助筛选，尚未逐张人工确认。旧测试集多次用于版本对比。",
             "测试图均有标注目标，误检计数无法衡量无打火机画面中的误报率。",
            f"验证集 mAP50–95 最高为 {best[MAP]:.2%}，出现在第 {best['epoch']:.0f} 轮。部署采用训练器保存的 weights/best.pt。",
            "", "![V6 和 V9](v6_vs_v9.png)", "", "## 相同测试图上的批量评估", "",
            "mAP 按完整置信度曲线计算。命中、误检和漏检另按置信度 0.399、匹配 IoU > 0.45 的混淆矩阵统计。", "",
            "| 测试组 | 版本 | mAP50 | mAP50–95 | 命中 | 误检 | 漏检 | 精确率 | 召回率 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s in SPLITS:
        for ver in WEIGHTS:
            m, c = metrics[f"{s}_{ver}"], metrics[f"{s}_{ver}_conf0399"]
            rows.append(f"| {LABELS[s]} | {ver} | {m[MAP50]:.2%} | {m[MAP]:.2%} | {c['tp']:.0f} | "
                        f"{c['fp']:.0f} | {c['fn']:.0f} | {c['precision']:.2%} | {c['recall']:.2%} |")
    rows += ["", "## 定位服务逐张推理与 PICO 回放", "",
             "CUDA FP32，640，置信度 0.28，最多 5 个候选。按置信度从高到低一一匹配，IoU > 0.45。"
             "更高门槛在候选上筛选。PICO 旧图属于原始组。回放仅标出指定目标，不能据此统计其他框的误检。",
             "", "| 阈值 | 版本 | 全部命中 / 误检 / 漏检 | PICO 旧图命中 / 误检 / 漏检 | 回放任意框命中 | 回放最高分框命中 |",
             "|---|---|---:|---:|---:|---:|"]
    for t in map(str, THRESHOLDS):
        for ver, info in runtime.items():
            counts, hits = info["counts"][t], info["replay"][t]
            fmt = lambda s: " / ".join(str(counts[s][k]) for k in ("tp","fp","fn"))
            rows.append(f"| {t} | {ver} | {fmt('all')} | {fmt('pico')} | {hits['any_hit']}/{hits['frames']} | "
                        f"{hits['top1']}/{hits['frames']} |")
    rows += ["", "回放来自一次历史桌面拍摄，目标位置为近似标注。置信度 0.50 仅模拟首次定位的分数门槛，"
             "不含深度、连续帧确认和锚点逻辑。需另做真机测试才能判断跟随效果。",
             "", "![桌面局部示例](pico_examples.png)", "",
             "第 269、294 帧中，V9 新增了对指定目标的命中。第 271 帧中，V9 给另一个物体更高的分数，"
             "第 274 帧中则漏掉了指定目标。只保留最高分框时，需要留意多物体场景下的目标切换。",
             "", "## 逐轮曲线", "", "![逐轮曲线](training_v6_vs_v9.png)", "",
             "分组曲线见各组的 comparison.png 文件。原始逐轮数据在 results.csv，评估明细在 comparison_metrics.json 和 runtime_metrics.json。",
             "", "## 权重 SHA-256", ""]
    rows += [f"- {ver} `{info['sha256']}`" for ver, info in runtime.items()]
    (RUN/"TRAINING_REPORT.md").write_text("\n".join(rows)+"\n", encoding="utf-8")
    bundle = RUNS/"lighter_v9_results_and_curves.zip"
    with ZipFile(bundle, "w", ZIP_DEFLATED) as archive:
        for item in [*RUN.iterdir(), WEIGHTS["v9"]]:
            if item.is_file() and item.suffix in {".pt", ".png", ".json", ".csv", ".yaml", ".md"}:
                archive.write(item, item.relative_to(RUN))
    with ZipFile(bundle) as archive:
        assert archive.testzip() is None
    print(bundle)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["evaluate", "deployed", "report", "smoke"])
    mode = parser.parse_args().mode
    assert digest(V6) == V6_HASH
    assert len(history(RUN / "results.csv")) == EPOCHS and (RUN / "data_preparation.json").is_file()
    globals()[mode]()
