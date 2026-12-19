"""Verify the bounded loader receipt independently against the pinned split."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re
from zipfile import ZipFile
from validate_bugs261 import launcher


def check(run):
    if not __debug__ or not re.fullmatch("six-win-val-bugs261-[a-z0-9-]{4,28}", run):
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
    assert outer["runnerSha256"] == report["runner"] == sha256(Path("Tools/load_bugs261.py").read_bytes()).hexdigest()
    assert report["status"] == "DATASET_READ_ONLY_CHECKED" and report["samples"]
    assert not any(report[k] for k in ("accepted_for_deployment", "training_started", "independent_review_verified"))
    assert set(report["results"]) == {"train", "valid"}
    raw = Path("Reports/bugs261-20261219/candidate.json").read_bytes()
    assert sha256(raw).hexdigest() == report["candidate"] == "43b3a5cc85506949e3e6217f1ff3c1f3725f7c1a809e5286e30ca1bda96e9367"
    candidate = json.loads(raw)
    base = Path("Reports/source-boundary794-20261219/candidate.json").read_bytes()
    extra = Path("Reports/picf828-20261219/bugs34.zip")
    assert sha256(base).hexdigest() == candidate["base"]
    assert sha256(extra.read_bytes()).hexdigest() == candidate["extra"]
    previous = json.loads(base)
    assert previous["hashes"]["valid.txt"] == candidate["hashes"]["valid.txt"]
    with ZipFile(extra) as z:
        manifest = json.loads(z.read("manifest.json"))
    groups = manifest["groups"]
    assert len(groups) == 30 and groups == candidate["groups"]
    added = [["bugs/"+r["key"],"train",r["frame"],r["label"]] for r in manifest["records"]]
    assert sorted(k for g in groups.values() for k in g) == sorted(r[0][5:] for r in added)
    assert len(added) == 34 and candidate["records"] == previous["records"] + added
    assert len({r[2] for r in candidate["records"]}) == 261
    for side, expected, empty in [("train", 245, 50), ("valid", 16, 1)]:
        rows = sorted(r for r in candidate["records"] if r[1] == side)
        assert len(rows) == len({r[0] for r in rows}) == expected
        assert not any(r[0] == "bugs/oi-41eec28d727a251d" for r in rows)
        assert any(r[0] == "bugs/commons-63872375" for r in rows) == (side == "valid")
        digest = sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
        assert report["results"][side] == dict(images=expected, empty=empty, padded_count=34 if side=="train" else 0,
                                               classes=candidate["boxes"][side], membership=digest)
    return sha256((folder/"report.json").read_bytes()).hexdigest()


if __name__ == "__main__":
    print(check(sys.argv[1]))
