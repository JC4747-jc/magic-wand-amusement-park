"""Verify source, label and inference bindings without another model run."""
import json, sys, hashlib
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
sys.path.insert(0,"Tools")
from bug_source_intake import tokens
assert __debug__
here=Path(__file__).parent
local=Path(".codex-tmp/yolo-training")
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
seen=set()
counts=Counter()
hits=[]
out=[]
for i,prefix in enumerate(["","long-"],1):
    run=f"silverfish-20261221-r{i}"
    art=local/"artifacts"/run
    log=here.parent/run/"resources.json"
    guard=read(log)
    a=read(art/"report.json")
    b=here/(prefix+"binding.json")
    z=here/(prefix+"labels.zip")
    assert guard["runId"]==run and guard["exitCode"]==0 and guard["guardStop"] is None
    assert guard["runnerSha256"]==sha(art/"runner.py")==a["admission"]["runner_sha256"]
    assert guard["launcherSha256"]==sha(here/"run.ps1")
    assert a["plan_sha256"]==sha(b)==sha(art/"comparison-plan.json")
    assert not a["training_started"] and not a["production_activated"] and a["status"]=="DIAGNOSTIC_COMPLETED"
    model,=a["models"]
    assert model["sha256"]=="005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe"
    assert read(b)["labels_sha256"]==sha(z)
    rows=read(b)["records"]
    with ZipFile(z) as labels:
        assert len(labels.namelist())==len(rows)==len(model["images"])==len(a["input_hashes"])
        for row,x in zip(rows,model["images"],strict=True):
            assert row["key"]==x["image_id"] and not row["boxes"]
            assert labels.read(row["label"])==b"" and row["label"].startswith(row["side"]+"/labels/")
            assert row["license"].endswith("publicdomain/zero/1.0/")
            keys=tokens(row)|{row["frame"],row["sha256"],row["group"],row["key"]}
            assert not seen.intersection(keys)
            seen.update(keys)
            frame=local/"silverfish-20261221/frames"/(row["key"]+".jpg")
            assert sha(frame)==row["frame"]==a["input_hashes"][frame.as_posix()]
            assert sha(frame.parent.parent/frame.name)==row["sha256"]
            counts[row["side"]]+=1
            if x["predictions"]:hits.append(dict(x,side=row["side"]))
    out.append(dict(run=run,weights=model["sha256"],inputs=sha(b),report=sha(art/"report.json"),
                    resources=sha(log),runner=sha(art/"runner.py"),minSampleFreeGiB=min(s["freeRAMGiB"] for s in guard["samples"]),
                    results=model["images"]))
assert counts=={"train-candidate":6,"dev-eval":3}
assert [x["image_id"] for x in hits]==["inat-photo-738851333"]
assert [p["species"] for p in hits[0]["predictions"]]==["Cockroach"]*2
result=dict(counts=counts,runs=out,failed_negative=hits[0]["image_id"],independent=False,deployed=False)
(here/"evidence.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
print(counts,hits[0]["image_id"])
