"""Reconcile explicit split fingerprints, guarded fits and paired replay."""
from positive_fit import report, sha, canonical, pinned, save
from positive_compare import references
from windows_statue_training_policy import RUNS, digest
from score_six_boxes import score
from pathlib import Path
import json,sys
assert __debug__
art=Path(".codex-tmp/yolo-training/artifacts")
read=lambda path:json.loads(path.read_bytes())
candidate=report/"candidate.json"
data=json.loads(pinned(candidate,"99294441554020dda5d38cd22cfb20ff231a451544ca5e685526c8f5d4b0ea75"))
old=read(report.parent/"bugs-win-source-20261219-r1/report.json")
inputs={}

def inspect(name,worker,ps):
    guard=report.parent/name/"resources.json"
    raw=art/name/"report.json"
    g=read(guard)
    assert g["runId"]==name and g["exitCode"]==0 and g["guardStop"] is None
    assert g["runnerSha256"]==digest(worker)
    assert g["launcherSha256"]==digest(ps)
    inputs[name]=dict(resources=digest(guard),report=digest(raw),runner=digest(worker),
                      launcher=digest(ps),seconds=g["seconds"],
                      minSampleRAMGiB=min(x["freeRAMGiB"] for x in g["samples"]))
    return read(raw)

for smoke,n in [("smoke-",1),("",20)]:
    name="bugs-win-positive-"+smoke+"20261221-r1"
    j=inspect(name,".codex-tmp/fit-positive-20261221.py",".codex-tmp/fit-positive-20261221.ps1")
    assert j["runner"]==inputs[name]["runner"] and j["dev"]==digest(candidate)
    assert j["source"]==old["source"] and j["delta_helper"]==digest("Tools/positive_fit.py")
    assert j["status"]=="CANDIDATE_TRAINED_DEVELOPMENT_ONLY" and not j["accepted_for_deployment"]
    assert j["best"]==digest(art/name/"best.pt")==digest(RUNS/name/"train/weights/best.pt")
    assert j["loaded"]["valid"]==old["loaded"]["valid"]
    for side,count in [("train",254),("valid",16)]:
        rows=sorted(r for r in data["records"] if r[1]==side)
        assert len(rows)==count==j["loaded"][side]["images"]
        assert sha(canonical(rows))==j["loaded"][side]["membership"]
    s=j["stats"]
    assert s["optimizer_steps"]==s["batches"]==64*n and s["parameter_changed"]
    assert len(j["metrics"])==len(s["epochs"])==n
    inputs[name].update(best=j["best"],loaded=j["loaded"],steps=s["optimizer_steps"],
        minSampleGPUMiB=min(x["gpu_free_bytes"] for x in j["samples"])//2**20,
        top=max(j["metrics"],key=lambda x:float(x["metrics/mAP50-95(B)"])))
    print(name,j["best"],inputs[name]["top"]["metrics/mAP50-95(B)"])
assert j["options"]==old["options"]
if len(sys.argv)==1:sys.exit(0)
r=inspect(sys.argv[1],report/"paired.py",report/"paired.ps1")
assert r["status"]=="DIAGNOSTIC_COMPLETED" and not r["production_activated"] and not r["training_started"]
assert r["evaluator"]==digest("Tools/positive_compare.py") and r["plan_sha256"]==digest(candidate)
model,=r["models"]
assert model["best"]==j["best"]
baseline,contrast=references()
models=[]
for a,b in zip(baseline,contrast,strict=True):
    assert a["best"]==b["best"]
    sets={"original":a["sets"]["original"]}
    for prefix,m in [("positive",b),("negative",a)]:
        for side in ("dev-eval","train-candidate"):
            sets[prefix+"-"+side]=m["sets"][side]
    models.append(dict(tag=a["tag"],best=a["best"],sets=sets))
models.append(model)
names=j["names"]
members={Path(k).name:(side,h) for k,side,h,_ in data["records"]}
held=set(data["excluded_new_eval"])
def count(frames,threshold):
    totals={c:dict(tp=0,fp=0,fn=0) for c in names}
    for frame in frames.values():
        matched=score(names,frame["truth"],[p for p in frame["detections"] if p[1]>=threshold])
        if threshold==.399:assert matched==frame["counts"]
        for c in names:
            for field,n in matched[c].items():totals[c][field]+=n
    return totals
summary={}
for m in models:
    stats={}
    seen=set()
    assert m["sets"].keys()==models[0]["sets"].keys()
    for key,section in m["sets"].items():
        ref=models[0]["sets"][key]
        assert ref["inputs"]==section["inputs"] and ref["max_det"]==section["max_det"]
        frames=section["frames"]
        assert frames.keys()==ref["frames"].keys()
        for k,f in frames.items():
            assert k not in seen and all(f[t]==ref["frames"][k][t] for t in ("image","truth"))
            seen.add(k)
            if key.endswith("dev-eval"):
                assert k not in members and k in held
            else:
                assert members[k]==("valid" if key=="original" else "train",f["image"])
        assert count(frames,.399)==section["classes"]
        stats[key]={"router":section["classes"],"half":count(frames,.5)}
        if not key.endswith("train-candidate"):
            print(m["tag"],key,stats[key]["router"],stats[key]["half"])
    assert len(seen)==35 and held<=seen
    summary[m["tag"]]=stats
save(report/"evidence.json",canonical(dict(runs=inputs,new=model,summary=summary,independent=False,deployed=False)))
