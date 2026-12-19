"""Verify the bounded loader receipt independently against the pinned split."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re
from garden_candidate import check_groups, bull, second, base_pin, pinned
from validate_garden import launcher


def check(run):
    if not __debug__ or not re.fullmatch("six-win-val-garden-[a-z0-9-]{4,28}", run):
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
    assert outer["runnerSha256"] == report["runner"] == sha256(Path("Tools/load_garden.py").read_bytes()).hexdigest()
    assert report["status"] == "DATASET_READ_ONLY_CHECKED" and report["samples"]
    assert not any(report[k] for k in ("accepted_for_deployment", "training_started", "independent_review_verified"))
    raw = Path("Reports/garden207-20261219/candidate.json").read_bytes()
    assert sha256(raw).hexdigest() == report["candidate"] == "8b45735230b937b7eb23754cda6990c5947f66e7f6369e792b3be9dbc3f19ef8"
    candidate = json.loads(raw)
    base = json.loads(pinned(Path("Reports/six-ready-20261219/manifest.json"),base_pin))
    records = candidate["records"]
    check_groups(records)
    for change in ("split", "unlink", "both-valid", "remove"):
        changed = [r.copy() for r in records]
        for row in changed:
            if row[0] == second:
                if change == "split": row[1] = "valid"
                if change == "unlink": row[4] = second
            if change == "both-valid" and row[0] in (bull,second): row[1] = "valid"
        if change == "remove": changed = [r for r in changed if r[0]!=bull]
        try:
            check_groups(changed)
        except ValueError:
            continue
        raise AssertionError(change)
    assert set(report["results"]) == {"statue","tree"}
    for p, n in [("tree",9),("statue",13)]:
        rows = {r[0]:r for r in records if r[0].startswith(p+"/")}
        old = [r for r in base["records"] if r["key"].startswith(p+"/")]
        assert len(rows) == len(old)+n
        extra = dict(rows)
        for r in old:
            k = r["key"]
            t = extra.pop(k)
            label = r["path"].replace("/images/","/labels/").rsplit(".",1)[0]+".txt"
            assert t == [k,r["side"],base["files"][r["path"]],base["files"][label],r["group"]]
        batch, pin = candidate["sources"][p]
        doc = json.loads(pinned(Path("Reports")/batch/"binding.json",pin))
        for r in doc["records"]:
            k = p+"/commons-"+str(r["source"]["id"])
            if r["status"] == "hold":
                assert k not in rows
                continue
            assert extra.pop(k) == [k,"train",r["sha256"],r["label"],r.get("group",k)]
        assert not extra
        for side in ("train","valid"):
            members = sorted(r[:4] for r in rows.values() if r[1]==side)
            m = sha256(json.dumps(members,separators=(",",":")).encode()).hexdigest()
            counts = candidate["profiles"][p][side]
            assert report["results"][p][side] == dict(**counts,membership=m,boxes_checked=sum(counts["classes"].values()))
    print("185 old matched, 22 new training only, 4 group guards passed",sha256((folder/"report.json").read_bytes()).hexdigest())

if __name__=="__main__":
    check(sys.argv[1])
