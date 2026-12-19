"""Recheck every route result and build an optional local overlay viewer."""
from pathlib import Path
from hashlib import sha256
import sys,json,math
from check_roach_groups import verify,out
from score_six_boxes import score
from check_sourcebugs_comparison import filtered
from launch_roach_groups import launcher

report=Path("Reports/six-win-val-insect-20261219-r4")
local=Path(".codex-tmp/yolo-training")
modes=["raw","filtered","probe","up960","original640","original960"]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(files):
    if not __debug__:
        raise ValueError("Assertions required")
    r=json.loads((report/"report.json").read_bytes())
    a=json.loads((report/"resources.json").read_bytes())
    assert r["run_id"]==report.name==a["runId"] and a["exitCode"]==0 and not a["guardStop"]
    assert a["launcherSha256"]==sha256(launcher()).hexdigest()
    assert r["runner"]==digest(Path("Tools/replay_roach_groups.py"))==a["runnerSha256"]
    assert r["status"]=="VALIDATED_DEVELOPMENT_ONLY" and r["profile"]["max_det"]==8
    assert not any(r[k] for k in ("accepted_for_deployment","training_started","independent_review_verified"))
    assert verify(files)==r["binding"]=="79e4d3e38193f5c4c57ce9b64190f7168e38b35291dddd7741c4c233a2427598"
    ref=Path("Reports/six-win-val-sourcebugs-20261219-r1/report.json")
    assert digest(ref)==r["reference"]=="975405c7a9afc6edec67e2eee21101fb7ed8c61c6f7124fa3fbdcb51c7b1edb0"
    prev=json.loads(ref.read_bytes())["comparison"]["runs"]
    items={t["key"]:t for t in json.loads((out/"binding.json").read_bytes())["records"] if t["status"]=="pending-review"}
    names=["Cockroach","Spider"]
    assert set(r["models"])==set(prev)=={"prior","candidate","isolated"}
    summary={}
    for tag,model in r["models"].items():
        assert model["weights"]==prev[tag]["best"] and model["rows"].keys()==items.keys()
        assert r["inputs"]==prev[tag]["router"]["inputs"]
        if files:
            assert digest(local/"artifacts"/prev[tag]["trainingRun"]/"best.pt")==model["weights"]
        summary[tag]={}
        for mode in modes:
            config=r["effective"]["raw" if mode=="filtered" else mode]
            conf=.05 if mode=="probe" else .399
            assert config==dict(device="cuda:0",half=False,conf=conf,iou=.7,max_det=8,imgsz=960 if mode.endswith("960") else 640)
            totals={s:[0,0,0] for s in ("single","multiple","hotel","all")}
            for key,t in items.items():
                row=model["rows"][key]
                assert row["truth"]==t["gt"] and row["frame"]==t["frame"]
                pred=row[mode]
                assert len(pred)<=8
                if mode=="filtered":
                    assert pred==filtered(row["raw"],names)
                if mode.startswith("original"):
                    l,u,x,y=t["content"]
                    w,h=t["size"]
                    if "crop" in t:
                        assert row["sourceCrop"]==t["crop"]
                        x0,y0,x1,y1=t["crop"]
                        w,h=x1-x0,y1-y0
                    for (c,v,b),(name,value,box) in zip(row["native"][mode],pred,strict=True):
                        assert (c,v)==(name,value)
                        for i,pixel in enumerate(b):
                            start,end=(l,x) if i%2==0 else (u,y)
                            assert abs(pixel/(w,h)[i%2]*(end-start)+start-box[i])<1e-5
                for name,value,(x,y,X,Y) in pred:
                    assert name in names and conf<=value<=1 and 0<=x<X<=640 and 0<=y<Y<=480
                counts=score(names,t["gt"],pred)
                assert row["counts"][mode]==counts
                group="hotel" if t.get("selection",[])[:2]==[6,0] else "single" if len(t["gt"])==1 else "multiple"
                for category in (group,"all"):
                    for i,s in enumerate(("tp","fp","fn")):
                        totals[category][i]+=sum(v[s] for v in counts.values())
            summary[tag][mode]=totals
    return summary,items,r["models"]


if __name__=="__main__":
    render="--viewer" in sys.argv
    summary,items,models=check(render)
    if (report/"scores.json").exists():
        assert json.loads((report/"scores.json").read_bytes())==summary
    pre=json.loads((report/"preflight.json").read_text(encoding="utf-8-sig"))
    assert pre["runId"]==report.name and pre["mode"]=="VALIDATION_ADMISSION"
    assert pre["admittedForActualTraining"] and not pre["trainingStarted"] and pre["lighterTrainingExcluded"]
    if render:
        payload=json.dumps(dict(items=items,models=models),ensure_ascii=False).replace("<",r"\u003c")
        html=Path("Tools/insect_replay.html").read_text(encoding="utf8").replace("/*DATA*/null",payload)
        html=html.replace("六帧对照","蟑螂十帧对照").replace("衣鱼不属于目标类别。","")
        html=html.replace("t.gt.length+' 只蜘蛛'", "t.gt.length+(t.gt[0][0]==='Cockroach'?' 只蟑螂':' 只蜘蛛')")
        html=html.replace("textContent=t.note","textContent=t.note+' · '+t.attribution")
        html=html.replace("原图模式将预测框映射回补边帧","双蟑螂样本只检测原图下部。原图模式将预测框映射回补边帧").replace("key.slice(11)","key.split('-').pop()")
        (local/out.name/"replay.html").write_text(html,encoding="utf8")
        from review_spiders import save
        save(report/"scores.json",json.dumps(summary,indent=2,sort_keys=True).encode())
    print(json.dumps(summary,indent=2,sort_keys=True))




