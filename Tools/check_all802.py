"""Verify the bounded loader receipt independently against the pinned split."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re
from collections import Counter
from validate_all802 import launcher


def check(run):
    if not __debug__ or not re.fullmatch("six-win-val-all802-[a-z0-9-]{4,28}", run):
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
    assert outer["runnerSha256"] == report["runner"] == sha256(Path("Tools/load_all802.py").read_bytes()).hexdigest()
    assert report["status"] == "DATASET_READ_ONLY_CHECKED" and report["samples"]
    assert not any(report[k] for k in ("accepted_for_deployment", "training_started", "independent_review_verified"))
    raw = Path("Reports/six802-20261219/manifest.json").read_bytes()
    assert sha256(raw).hexdigest() == report["candidate"] == "7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588"
    candidate = json.loads(raw)
    records = candidate["records"]
    assert len(records) == len({r["key"] for r in records}) == 802
    assert len({r["image"] for r in records}) == 798
    assert candidate["excluded"]["image"] not in {r["image"] for r in records}
    for field in ("image","group"):
        train = {r[field] for r in records if r["side"] == "train"}
        assert not any(r[field] in train for r in records if r["side"] == "valid")
    assert Counter(r["side"] for r in records) == {"train":706,"valid":96}
    assert set(report["results"]) == {"room","statue"}
    original = Path("Reports/six786-20261219/manifest.json").read_bytes()
    assert sha256(original).hexdigest() == "916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946"
    base = json.loads(original)
    assert records[:786] == base["records"]
    assert len(candidate["new_holds"]) == 8
    assert not set(candidate["new_holds"]) & {r["key"] for r in records}
    assert all(r["side"]=="train" for r in records[786:])
    assert Counter(r["key"].split("/")[0] for r in records[786:])=={"room":8,"statue":8}
    for name,h in base["hashes"].items():
        if name.endswith("valid.txt") or name.endswith("train.txt") and name.split("/")[0] not in report["results"]:
            assert candidate["hashes"][name]==h
    assert set(candidate["profiles"]) == {"tree","statue","pet","bugs","room","plant"}
    for p, splits in report["results"].items():
        assert set(splits) == {"train","valid"}
        for side, actual in splits.items():
            assert candidate["profiles"][p]["valid"]==base["profiles"][p]["valid"]
            members = sorted([r["key"],side,r["image"],r["label"]] for r in records
                             if r["key"].startswith(p+"/") and r["side"] == side)
            assert len(members) == actual["images"]
            m = sha256(json.dumps(members,separators=(",",":")).encode()).hexdigest()
            counts = candidate["profiles"][p][side]
            assert report["results"][p][side] == dict(**counts,membership=m,boxes_checked=sum(counts["classes"].values()))
    print("802 records and 4 changed-profile split summaries matched",sha256((folder/"report.json").read_bytes()).hexdigest())

if __name__=="__main__":
    check(sys.argv[1])
