"""Check source-isolated fit against the actual readback and both local best copies."""
from pathlib import Path
import math
import json
import hashlib
import sys
from check_bugs_source import check
from launch_bugs_source import launcher

readback = "six-win-val-bugs-source-20261219-r1"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(run, smoke, local=True):
    if not __debug__:
        raise ValueError("Assertions required")
    folder = Path("Reports")/run
    work = Path(".codex-tmp/yolo-training/artifacts")/run
    fit = Path("D:/MagicMRTraining/yolo-cuda-20261118/runs")/run/"train"
    assert check(readback) == "1495f631d3054baa239bb65898bc00678143448ef6c8d198332a2cbe2a3d8a60"
    ref = json.loads((Path("Reports")/readback/"report.json").read_bytes())
    outer = json.loads((folder/"resources.json").read_bytes())
    r = json.loads((folder/"report.json").read_bytes())
    assert outer["runId"] == r["run_id"] == run
    assert outer["exitCode"] == 0 and outer["guardStop"] is None and outer["samples"]
    assert r["status"] == "CANDIDATE_TRAINED_DEVELOPMENT_ONLY" and not r["accepted_for_deployment"]
    assert r["experiment"] == ("bugs-source-smoke" if smoke else "bugs-source")
    assert r["dev"] == ref["candidate"] and r["names"] == ["Cockroach","Spider"]
    assert outer["runnerSha256"] == r["runner"] == digest(Path("Tools/train_bugs_source.py"))
    assert outer["launcherSha256"] == hashlib.sha256(launcher()).hexdigest()
    assert r["dataset_helper"] == digest(Path("Tools/bugs_source_candidate.py"))
    assert r["policy"] == digest(Path("Tools/windows_statue_training_policy.py"))
    assert r["source"] == "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"
    assert set(r["loaded"]) == {"train", "valid"}
    for split, row in r["loaded"].items():
        assert set(row) == {"images","classes","membership"}
        assert all(ref["results"][split][k] == v for k, v in row.items())
    n = 1 if smoke else 20
    assert len(r["metrics"]) == len(r["stats"]["epochs"]) == r["options"]["epochs"] == n
    assert r["stats"]["parameter_changed"] and r["stats"]["optimizer_steps"] == r["stats"]["batches"] == 53*n
    assert [int(row["epoch"]) for row in r["metrics"]] == list(range(1,n+1))
    assert all(math.isfinite(float(v)) for row in r["metrics"] for v in row.values())
    if local:
        assert digest(work/"report.json") == digest(folder/"report.json")
        assert digest(work/"best.pt") == digest(fit/"weights/best.pt") == r["best"]
    return dict(run=run, best=r["best"], epochs=n, batches=r["stats"]["batches"],
                min_sampled_ram_gib=round(min(x["host_free_bytes"] for x in r["samples"])/2**30,3),
                seconds=outer["seconds"], local_weights_verified=local)


if __name__ == "__main__":
    for smoke, run in [(True,"bugs-win-source-smoke-20261219-r2"), (False,"bugs-win-source-20261219-r1")]:
        print(validate(run, smoke, "--local" in sys.argv))

