"""Verify the bounded loader receipt independently against the pinned split."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re
from collections import Counter
from validate_all786 import launcher


def check(run):
    if not __debug__ or not re.fullmatch("six-win-val-all786-[a-z0-9-]{4,28}", run):
        raise ValueError("Need assertions and a valid run id")
    folder = Path("Reports")/run
    report = json.loads((folder/"report.json").read_bytes())
    outer = json.loads((folder/"resources.json").read_bytes())
    pre = json.loads((folder/"preflight.json").read_bytes())
    assert outer["runId"] == report["run"] == pre["runId"] == run
    assert pre["admittedForActualTraining"] and pre["mode"] == "VALIDATION_ADMISSION"
    assert outer["exitCode"] == 0 and outer["guardStop"] is None and outer["samples"]
    assert not outer["trainingAttempted"] and not pre["trainingStarted"]
    assert outer["launcherSha256"] == sha256(launcher()).hexdigest()
    assert outer["runnerSha256"] == report["runner"] == sha256(Path("Tools/load_all786.py").read_bytes()).hexdigest()
    assert report["status"] == "DATASET_READ_ONLY_CHECKED" and report["samples"]
    assert not any(report[k] for k in ("accepted_for_deployment", "training_started", "independent_review_verified"))
    raw = Path("Reports/six786-20261219/manifest.json").read_bytes()
    assert sha256(raw).hexdigest() == report["candidate"] == "916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946"
    candidate = json.loads(raw)
    records = candidate["records"]
    assert len(records) == len({r["key"] for r in records}) == 786
    assert len({r["image"] for r in records}) == 782
    assert candidate["excluded"]["image"] not in {r["image"] for r in records}
    for field in ("image","group"):
        train = {r[field] for r in records if r["side"] == "train"}
        assert not any(r[field] in train for r in records if r["side"] == "valid")
    assert Counter(r["side"] for r in records) == {"train":690,"valid":96}
    assert set(report["results"]) == set(candidate["profiles"]) == {"tree","statue","pet","bugs","room","plant"}
    for p, splits in report["results"].items():
        assert set(splits) == {"train","valid"}
        for side, actual in splits.items():
            members = sorted([r["key"],side,r["image"],r["label"]] for r in records
                             if r["key"].startswith(p+"/") and r["side"] == side)
            assert len(members) == actual["images"]
            m = sha256(json.dumps(members,separators=(",",":")).encode()).hexdigest()
            counts = candidate["profiles"][p][side]
            assert report["results"][p][side] == dict(**counts,membership=m,boxes_checked=sum(counts["classes"].values()))
    print("786 records and 12 split summaries matched",sha256((folder/"report.json").read_bytes()).hexdigest())

if __name__=="__main__":
    check(sys.argv[1])
