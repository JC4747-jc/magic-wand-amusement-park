"""Build the V6 + modern Khnh split, then fine-tune YOLO26n from the pinned V6 checkpoint."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
from zipfile import ZipFile

from khnh_boxes import WORK, yolo_text
from train_lighter_v5 import DATA_ROOT, ROOT, RUNS


V6 = RUNS / "lighter-yolo26n-assgn2-v6-50e/weights/best.pt"
V6_HASH = "999bca4f5bf96aeed3ac0f1047e31530e4eb4584873c85dd5bd00031fc71fb3a"
BASE = DATA_ROOT / "detect_merged_v6_assgn2"
MODERN = WORK / "modern_v1"
OUT = DATA_ROOT / "detect_merged_v9_modern"
RUN = RUNS / "lighter-yolo26n-modern-v9-35e"
SUBSETS = ("old", "freeze", "assgn2", "modern")
SPLITS = ("train", "valid", "test")
EPOCHS = 35


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def choose(items, audit):
    """Keep held-out sets intact. Only one video frame per 20-frame interval per clip."""
    selected, excluded = [], {}
    videos = {}
    photos = set()
    groups = {}
    for item in items:
        idx = item["index"]
        record = audit[idx]
        assert record["name"] == item["original"] and record["sha"] == item["sha256_bgr_pixels"]
        if not item["boxes"]:
            continue
        split = item["split"]
        assert groups.setdefault(item["group"], split) == split
        if record["near_old"] or any(i.startswith("exact_") for i in record["issues"]):
            excluded[idx] = "similar to earlier sources"
        elif item["v8"] and item["previous_split"] != split:
            excluded[idx] = "previous holdout conflict"
        elif item["state"] == "video":
            assert split == "train" and len(item["boxes"]) == 1
            key = (item["group"], (item["frame"] - 1) // 20)
            videos.setdefault(key, []).append(item)
        else:
            assert item["state"] == "photo"
            h = record["dh"]
            if h in photos:
                excluded[idx] = "same photo difference hash"
                continue
            photos.add(h)
            selected.append(item)
    for group in videos.values():
        # Prefer the center of the interval, avoiding especially tiny or occluded views.
        def score(m):
            a, b, x, y = m["boxes"][0]
            short = min((x-a)*640, (y-b)*360)
            return min(short, 24) - abs((m["frame"]-1) % 20 - 9.5) * .55
        keyframe = max(group, key=score)
        for item in group:
            if item is keyframe:
                selected.append(item)
            else:
                excluded[item["index"]] = "video subsampling"
    return selected, excluded


def prepare():
    if OUT.exists():
        raise FileExistsError(OUT)
    snapshot = MODERN / "annotations.json"
    data = json.loads(snapshot.read_bytes())
    assert len(data["images"]) == 5183 and data["counts"]["positive"] == 1788
    audit = json.loads((DATA_ROOT/"audit_khnh/staging.json").read_bytes())["images"]
    picked, excluded = choose(data["images"], audit)
    assert len(excluded) + len(picked) == data["counts"]["positive"]
    manifest = []
    for split in SPLITS:
        for kind in ("images", "labels"):
            shutil.copytree(BASE / split / kind, OUT / split / kind)
    with ZipFile(MODERN / "Khnh-modern-boxed.zip") as archive:
        assert archive.read("annotations.json") == snapshot.read_bytes()
        for item in picked:
            path = item["exported"]
            split = item["split"]
            assert path.startswith(split + "/images/") and split in SPLITS
            name = "modern_" + Path(path).name
            label = path.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
            text = yolo_text(item["boxes"])
            assert archive.read(label) == text.encode() and text
            (OUT/split/"images"/name).write_bytes(archive.read(path))
            (OUT/split/"labels"/Path(name).with_suffix(".txt")).write_bytes(text.encode())
            manifest.append(dict(index=item["index"], image=name, split=split,
                                 group=item["group"], frame=item["frame"], source=item["state"]))
        for filename in ("README.dataset.txt", "README.roboflow.txt"):
            (OUT/("modern_" + filename)).write_bytes(archive.read(filename))
    config = (f"path: {OUT.as_posix()}\ntrain: train/images\nval: valid/images\n"
              "test: test/images\nnc: 1\nnames: [lighter]\n")
    (OUT/"data.yaml").write_text(config, encoding="utf-8")
    tested = set()
    for subset in SUBSETS:
        if subset == "modern":
            names = [r["image"] for r in manifest if r["split"] == "test"]
        else:
            names = [Path(line).name for line in (BASE/f"{subset}_test.txt").read_text().splitlines() if line]
        assert names and tested.isdisjoint(names)
        tested.update(names)
        paths = [(OUT/"test/images"/n).as_posix() for n in names]
        (OUT/f"{subset}_test.txt").write_text("\n".join(paths)+"\n", encoding="utf-8")
        (OUT/f"{subset}_eval.yaml").write_text(config.replace("test: test/images",
            f"test: {subset}_test.txt"), encoding="utf-8")
    counts, instances, seen = {}, {}, {}
    for split in SPLITS:
        images = list((OUT/split/"images").glob("*.jpg"))
        labels = list((OUT/split/"labels").glob("*.txt"))
        assert {p.stem for p in images} == {p.stem for p in labels}
        for image in images:
            assert seen.setdefault(digest(image), split) == split, image
        if split == "test":
            assert tested == {p.name for p in images}
        counts[split] = len(images)
        instances[split] = sum(len(p.read_text().strip().splitlines()) for p in labels)
    report = dict(total=counts, boxes=instances, sha256=digest(snapshot), v6=digest(V6),
                  photos=Counter(m["split"] for m in manifest if m["source"]=="photo"),
                  videos=Counter(m["group"] for m in manifest if m["source"]=="video"),
                  filtered=Counter(excluded.values()))
    print(json.dumps(report, indent=2))
    (OUT/"preparation.json").write_text(json.dumps(dict(report, manifest=manifest, excluded=excluded),
                                                  indent=2), encoding="utf-8")


def train():
    os.environ.setdefault("YOLO_OFFLINE", "true")
    os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT/".codex-tmp"))
    from ultralytics import YOLO
    if RUN.exists():
        raise FileExistsError(RUN)
    if digest(V6) != V6_HASH:
        raise ValueError("V6 checkpoint does not match the project baseline")
    model = YOLO(str(V6))
    assert model.names == {0: "lighter"}
    model.train(data=str(OUT/"data.yaml"), epochs=EPOCHS, patience=0, imgsz=640, batch=16,
                device=0, workers=4, project=str(RUNS), name=RUN.name, exist_ok=False,
                optimizer="AdamW", lr0=.0002, cos_lr=True, warmup_epochs=2, warmup_bias_lr=.001,
                mosaic=.5, close_mosaic=10, seed=42, freeze=None, save_period=5, plots=True)
    shutil.copyfile(OUT/"preparation.json", RUN/"data_preparation.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "train"))
    args = parser.parse_args()
    (prepare if args.mode=="prepare" else train)()
