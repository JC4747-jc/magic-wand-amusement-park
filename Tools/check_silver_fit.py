"""Reconcile explicit split fingerprints, guarded fits and paired replay."""
from silver_fit import report, sha, canonical, pinned, save, bindings
from windows_statue_training_policy import RUNS, digest
from score_six_boxes import score
from pathlib import Path
import json,sys
assert __debug__
art=Path(".codex-tmp/yolo-training/artifacts")
read=lambda path:json.loads(path.read_bytes())
candidate=report/"candidate.json"
data=json.loads(pinned(candidate,"13589647bc9a05bc525e627cfa4da6d5d94e9e95b137835c9c60f890f3962dea"))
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
    name="bugs-win-silver-"+smoke+"20261221-r1"
    j=inspect(name,".codex-tmp/fit-silver-20261221.py",".codex-tmp/fit-silver-20261221.ps1")
    assert j["runner"]==inputs[name]["runner"] and j["dev"]==digest(candidate)
    assert j["source"]==old["source"] and j["delta_helper"]==digest("Tools/silver_fit.py")
    assert j["status"]=="CANDIDATE_TRAINED_DEVELOPMENT_ONLY" and not j["accepted_for_deployment"]
    assert j["best"]==digest(art/name/"best.pt")==digest(RUNS/name/"train/weights/best.pt")
    assert j["loaded"]["valid"]==old["loaded"]["valid"]
    for side,count in [("train",217),("valid",16)]:
        rows=sorted(r for r in data["records"] if r[1]==side)
        assert len(rows)==count==j["loaded"][side]["images"]
        assert sha(canonical(rows))==j["loaded"][side]["membership"]
    s=j["stats"]
    assert s["optimizer_steps"]==s["batches"]==55*n and s["parameter_changed"]
    assert len(j["metrics"])==len(s["epochs"])==n
    inputs[name].update(best=j["best"],loaded=j["loaded"],steps=s["optimizer_steps"],
        minSampleGPUMiB=min(x["gpu_free_bytes"] for x in j["samples"])//2**20,
        top=max(j["metrics"],key=lambda x:float(x["metrics/mAP50-95(B)"])))
    print(name,j["best"],inputs[name]["top"]["metrics/mAP50-95(B)"])
assert j["options"]==old["options"]
if len(sys.argv)==1:sys.exit(0)
run=sys.argv[1]
r=inspect(run,report/"paired.py",report/"paired.ps1")
assert r["status"]=="DIAGNOSTIC_COMPLETED" and r["evaluator"]==digest("Tools/silver_compare.py")
assert r["plan_sha256"]==digest(candidate) and not r["training_started"] and not r["production_activated"]
expected={"original":{Path(k).name:h for k,side,h,_ in data["records"] if side=="valid"}}
for x in bindings():
    expected.setdefault(x["side"],{})[x["key"]]=x["frame"]
assert len(set.union(*(set(x) for x in expected.values())))==25
for entry,fit in zip(r["models"],[old,j],strict=True):
    assert entry["best"]==fit["best"] and entry["sets"].keys()==expected.keys()
    for name,t in entry["sets"].items():
        frames=t["frames"]
        assert {k:f["image"] for k,f in frames.items()}==expected[name]
        baseline=r["models"][0]["sets"][name]
        assert t["inputs"]==baseline["inputs"]
        for key,f in frames.items():
            assert f["truth"]==baseline["frames"][key]["truth"]
            assert f["counts"]==score(j["names"],f["truth"],f["detections"])
        totals={c:{m:sum(f["counts"][c][m] for f in frames.values()) for m in ("tp","fp","fn")} for c in j["names"]}
        assert t["classes"]==totals
        half=[score(j["names"],f["truth"],[p for p in f["detections"] if p[1]>=.5]) for f in frames.values()]
        t["at_half"]={c:{m:sum(x[c][m] for x in half) for m in ("tp","fp","fn")} for c in j["names"]}
        print(entry["tag"],name,t["at_half"])
save(report/"thresholds.json",canonical({e["tag"]:{k:t["at_half"] for k,t in e["sets"].items()} for e in r["models"]}))
for entry in r["models"]:
    for t in entry["sets"].values():
        del t["at_half"]
save(report/"evidence.json",canonical(dict(runs=inputs,models=r["models"],deployment=False,independent=False)))

