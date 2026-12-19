"""Verify the bounded loader receipt independently against the pinned split."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re
from validate_bugs_source import launcher


def check(run):
    if not __debug__ or not re.fullmatch("six-win-val-bugs-source-[a-z0-9-]{4,28}", run):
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
    assert outer["runnerSha256"] == report["runner"] == sha256(Path("Tools/load_bugs_source.py").read_bytes()).hexdigest()
    assert report["status"] == "DATASET_READ_ONLY_CHECKED" and report["samples"]
    assert not any(report[k] for k in ("accepted_for_deployment", "training_started", "independent_review_verified"))
    assert set(report["results"]) == {"train", "valid"}
    raw = Path("Reports/source-boundary794-20261219/candidate.json").read_bytes()
    assert sha256(raw).hexdigest() == report["candidate"] == "98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c"
    candidate = json.loads(raw)
    for side, expected, empty in [("train", 211, 48), ("valid", 16, 1)]:
        rows = sorted(r for r in candidate["records"] if r[1] == side)
        assert len(rows) == len({r[0] for r in rows}) == expected
        assert not any(r[0] == "bugs/oi-41eec28d727a251d" for r in rows)
        assert any(r[0] == "bugs/commons-63872375" for r in rows) == (side == "valid")
        digest = sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
        assert report["results"][side] == dict(images=expected, empty=empty,
                                               classes=candidate["boxes"][side], membership=digest)
    return sha256((folder/"report.json").read_bytes()).hexdigest()


if __name__ == "__main__":
    print(check(sys.argv[1]))
