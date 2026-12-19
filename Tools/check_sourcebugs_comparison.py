"""Verify fixed validation membership and recompute route counts without loading weights."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
import json
import sys
from launch_bugs_comparison import launcher
from score_six_boxes import score

sys.path.insert(0, str(Path("object-detection-demo").resolve()))
from scene_protocol import suppress_overlaps


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def filtered(pred, names):
    boxes = []
    for label, confidence, xyxy in pred:
        box = dict(zip(("x1","y1","x2","y2"), xyxy, strict=True))
        box.update({"class":label, "confidence":confidence, "bbox":xyxy})
        boxes.append(box)
    return [[b["class"],b["confidence"],b["bbox"]] for b in suppress_overlaps(boxes, set(names))]


def verify(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    outer = json.loads((folder/"resources.json").read_bytes())
    report = json.loads((folder/"report.json").read_bytes())
    assert report["run_id"] == outer["runId"] == folder.name
    assert report["experiment"] == "compare716-bugs" and not report["accepted_for_deployment"]
    assert report["status"] == "VALIDATED_DEVELOPMENT_ONLY" and not outer["guardStop"] and outer["exitCode"] == 0
    assert outer["launcherSha256"] == sha256(launcher()).hexdigest()
    assert report["runner"] == outer["runnerSha256"] == digest(Path("Tools/compare_bugs_source.py"))
    assert report["helper"] == digest(Path("Tools/compare_candidates_716.py"))
    history = Path("Reports/bugs-716-results-20261219/comparison.json")
    assert digest(history) == "5546bb3bb6b2e20a104c02253b8e57131529212dfdbc452c743e23c8c7ecde9b"
    old = json.loads(history.read_bytes())["comparison"]
    candidate = Path("Reports/source-boundary794-20261219/candidate.json")
    assert digest(candidate) == "98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c"
    members = {k.split("/")[1]:h for k,s,h,_ in json.loads(candidate.read_bytes())["records"] if s=="valid"}
    d = report["comparison"]
    assert [d[k] for k in ("confidence","match_iou","nms_iou","ap_conf")] == [.399,.5,.7,.001]
    names = d["names"]
    assert names == ["Cockroach","Spider"] and len(members)==16
    assert set(d["runs"]) == {"prior","candidate","isolated"}
    result = {}
    for tag, run in d["runs"].items():
        if tag == "isolated":
            fit = Path("Reports/bugs-win-source-20261219-r1/report.json")
            assert run["trainingReport"] == digest(fit) and run["best"] == json.loads(fit.read_bytes())["best"]
        else:
            for field in ("best","mean","byImage","confusion"):
                assert run[field] == old["runs"][tag][field], (tag,field)
        if "--local" in sys.argv:
            local = Path(".codex-tmp/yolo-training/artifacts")/run["trainingRun"]
            assert digest(local/"report.json") == run["trainingReport"]
            assert digest(local/"best.pt") == run["best"]
            if tag == "candidate":
                assert json.loads((local/"report.json").read_bytes()) == json.loads(history.with_name("fit.json").read_bytes())
        route = run["router"]
        assert route["inputs"] == d["runs"]["prior"]["router"]["inputs"]
        assert route["inputs"]["scene_protocol.py"] == digest(Path("object-detection-demo/scene_protocol.py"))
        assert route["inputs"]["score_six_boxes.py"] == digest(Path("Tools/score_six_boxes.py"))
        assert members.keys() == route["frames"].keys() == run["byImage"].keys()
        assert run["confusion"] == [[sum(m[i][j] for m in run["byImage"].values())
                                     for j in range(3)] for i in range(3)]
        raw = {n: Counter() for n in names}
        dedup = {n: Counter() for n in names}
        errors = {}
        changed = []
        for key,frame in route["frames"].items():
            assert frame["image"] == members[key]
            truth, pred = frame["truth"], frame["detections"]
            assert truth == d["runs"]["prior"]["router"]["frames"][key]["truth"]
            m = run["byImage"][key]
            assert [sum(row[j] for row in m) for j in range(2)] == [sum(t[0]==n for t in truth) for n in names]
            assert all(n in names and .399 <= c <= 1 for n,c,_ in pred)
            kept = filtered(pred,names)
            if kept != pred:
                changed.append(key)
            original = score(names,truth,pred)
            cleaned = score(names,truth,kept)
            assert frame["counts"] == original
            if any(c["fp"]+c["fn"] for c in original.values()):
                errors[key] = original
            for n in names:
                raw[n].update(original[n])
                dedup[n].update(cleaned[n])
        assert raw == route["classes"]
        result[tag] = dict(raw=raw, offline_dedup=dedup, raw_errors=errors, changed=changed)
    return result


if __name__ == "__main__":
    print(json.dumps(verify(Path("Reports")/sys.argv[1]),indent=2,sort_keys=True))
