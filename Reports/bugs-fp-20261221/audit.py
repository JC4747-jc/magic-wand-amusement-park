"""Offline cross-check of frozen insect development results. Run from repo root."""
import csv, hashlib, json
from pathlib import Path

assert __debug__
here = Path(__file__).resolve().parent
base = Path("Reports")
data = Path("D:/MagicMRTraining/yolo-cuda-20261118/datasets")
tmp = Path(".codex-tmp/yolo-training")
run = "bugs-win-source-20261219-r1"
key = "inat-photo-710617067"
pins = {}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(path):
    raw = path.read_bytes()
    pins[path.as_posix()] = sha(raw)
    return json.loads(raw)

boundary = base / "source-boundary794-20261219"
candidate = boundary / "candidate.json"
split = load(candidate)
sources = load(boundary / "source-tokens.json")["data"]
fit = load(base / run / "report.json")
assert pins[candidate.as_posix()] == fit["dev"]
assert sha((tmp / "artifacts" / run / "best.pt").read_bytes()) == fit["best"]
groups = {}
images = {}
for side in ("train", "valid"):
    rows = sorted(x for x in split["records"] if x[1] == side)
    assert sha(json.dumps(rows, separators=(",", ":")).encode()) == fit["loaded"][side]["membership"]
    name = side + ".txt"
    raw = (data / split["folder"] / name).read_bytes()
    assert sha(raw) == split["hashes"][name]
    paths = [Path(x) for x in raw.decode().splitlines()]
    lookup = {"bugs/" + p.stem:p for p in paths}
    assert len(lookup) == len(paths) == len(rows) == fit["loaded"][side]["images"]
    groups[side] = set()
    images[side] = {}
    for ident, _, img, label in rows:
        path = lookup[ident]
        assert path.parent.parent.name == side
        assert sha(path.read_bytes()) == img
        assert sha((path.parent.parent/"labels"/(path.stem+".txt")).read_bytes()) == label
        images[side][ident] = img
        groups[side].update(sources.get(ident, []))
        if ident == "bugs/" + key:
            assert side == "valid" and label == sha(b"") and sources[ident]

assert not groups["train"].intersection(groups["valid"])
assert not set(images["train"].values()).intersection(images["valid"].values())
records = load(tmp / "bugs-context-20261217/acquisition.json")["records"]
taxon = next(x["taxon"] for x in records if x["key"] == key)
related = {x["key"]:side for x in records if x["taxon"] == taxon
           for side in images if "bugs/" + x["key"] in images[side]}
comp = load(base / "six-win-val-sourcebugs-20261219-r1/report.json")["comparison"]
replay = base / "bugs-switch-20261221"
pic = load(replay/"evidence.json")["images"][key+".jpg"]
assert pic == images["valid"]["bugs/"+key]
direct = {}
for tag, model in comp["runs"].items():
    frames = model["router"]["frames"]
    assert {"bugs/"+k:v["image"] for k,v in frames.items()} == images["valid"]
    assert not frames[key]["truth"]
    direct[tag] = dict(weight=model["best"], detections=frames[key]["detections"],
                       totals=model["router"]["classes"])
assert direct["isolated"]["weight"] == fit["best"]
csvpath = replay/"r4-frames.csv"
pins[csvpath.as_posix()] = sha(csvpath.read_bytes())
with csvpath.open() as f:
    negatives = [r for r in csv.DictReader(f) if r["species"].startswith("negative-")]
assert len(negatives) == 12
scores = {}
for species, score, _ in direct["isolated"]["detections"]:
    events = [r for r in negatives if r["species"] == "negative-"+species]
    assert sorted(int(r["frame"]) for r in events) == list(range(157,163))
    assert all(r["status"].startswith("DEPTH_UNRELIABLE") for r in events)
    value, = set(float(r["confidence"]) for r in events)
    scores[species] = dict(original=score, bridge=value)
assert set(scores) == {"Spider","Cockroach"}
out = dict(inputs=pins, developmentOnly=True, deploymentApproved=False,
           image=pic, taxon=taxon, sameTaxonInAcquisitionBatch=related,
           checked=fit["loaded"], sharedImageHashes=0, sharedRecordedTokens=0,
           routerConfidence=comp["confidence"], models=direct, bridgeFrames=[157,162],
           scores=scores, negativePassed=False)
(here/"evidence.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
print(related,scores)
