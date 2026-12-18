"""Offline small-object pilot. Never writes to the deployment weights or source dataset."""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Find lighter/detect_merged_v8_khnh"
OUT = ROOT / "Find lighter/runs/detect/pico-small-pilot"
sys.path.insert(0, str(ROOT / "object-detection-demo"))
from detector_config import WEIGHTS_PATH


def train():
    from PIL import Image
    from ultralytics import YOLO
    work = OUT / "data"
    work.mkdir(parents=True, exist_ok=False)
    counts = {}
    for split in ("train", "valid"):
        for kind in ("images", "labels"):
            (work/split/kind).mkdir(parents=True)
        files = sorted((DATA/split/"images").glob("*.*"))
        if len(files) != {"train": 783, "valid": 180}[split]:
            raise RuntimeError("Unexpected data split")
        extra = 0
        for image in files:
            label = DATA/split/"labels"/(image.stem+".txt")
            with Image.open(image) as im:
                w, h = im.size
            scale = 640/max(w, h)
            boxes = [list(map(float, line.split())) for line in label.read_text().splitlines() if line.strip()]
            small = any(16 <= min(b[3]*w, b[4]*h)*scale <= 48 for b in boxes)
            # Independent augmentation on the additional draw. Use only the
            # existing training split, never the 19 diagnostic frames.
            repeat = split == "train" and (small or "pico" in image.name.lower())
            for prefix in (("", "extra_") if repeat else ("",)):
                shutil.copyfile(image, work/split/"images"/(prefix+image.name))
                shutil.copyfile(label, work/split/"labels"/(prefix+label.name))
            extra += int(repeat)
        counts[split] = dict(images=len(files), extra=extra)
    print(counts, flush=True)
    (OUT/"samples.json").write_text(json.dumps(counts, indent=2))
    config = work/"data.yaml"
    config.write_text(f"path: {work.as_posix()}\ntrain: train/images\nval: valid/images\nnames: [lighter]\n")
    YOLO(str(WEIGHTS_PATH)).train(data=str(config), epochs=12, patience=0, batch=16, imgsz=640,
        optimizer="AdamW", lr0=.0002, cos_lr=True, warmup_epochs=1, mosaic=.4, close_mosaic=4,
        device=0, workers=3, project=str(OUT), name="train", exist_ok=False, seed=42, plots=False)


def compare():
    import cv2
    from benchmark_pico_yolo import iou, samples, server, sha
    manifest = ROOT/"outputs/pico-yolo-v9-plan-20261214/historical-replay.json"
    cases = []
    for split in ("valid", "test"):
        for image in sorted((DATA/split/"images").glob("*.*")):
            bgr = cv2.imread(str(image))
            h, w = bgr.shape[:2]
            boxes = []
            for line in (DATA/split/"labels"/(image.stem+".txt")).read_text().splitlines():
                if not line.strip():
                    continue
                _, x, y, bw, bh = map(float, line.split())
                boxes.append([(x-bw/2)*w, (y-bh/2)*h, (x+bw/2)*w, (y+bh/2)*h])
            cases.append((split, image, boxes))
    replay = list(samples(manifest))
    report = {}
    for name, weights in [("v6", WEIGHTS_PATH), ("pilot", OUT/"train/weights/best.pt")]:
        server.WEIGHTS_PATH = weights
        server.ACTIVE_MODEL_LABEL = weights.stem
        cfg = server.InferenceConfig("0", False, 640, .28, .7, 5)
        model, device = server.load_model(cfg)
        server.warmup_model(model, cfg, device)
        stats = {}
        def check(groups, bgr, labels):
            pred = server.run_yolo_predict(model, bgr, device, cfg)[0].boxes.data.cpu().tolist()
            for threshold in (.28, .50):
                left = list(labels)
                tp = fp = 0
                for box in sorted(pred, key=lambda b: -b[4]):
                    if box[4] < threshold:
                        continue
                    overlaps = [iou(box, gt) for gt in left]
                    if overlaps and max(overlaps) > .45:
                        left.pop(overlaps.index(max(overlaps)))
                        tp += 1
                    else:
                        fp += 1
                for group in groups:
                    row = stats.setdefault(f"{group}_{threshold}", dict(images=0, hits=0, missed=0, extra=0))
                    row["images"] += 1
                    row["hits"] += tp
                    row["missed"] += len(left)
                    row["extra"] += fp
        for split, image, boxes in cases:
            groups = [split]
            if "pico" in image.name.lower():
                groups.append(split+"_pico")
            check(groups, cv2.imread(str(image)), boxes)
        for meta, _, img in replay:
            check(["desk_target_only"], img, [meta["target"]])
        report[name] = dict(sha256=sha(weights.read_bytes()), stats=stats)
    print(json.dumps(report, indent=2))
    (OUT/"comparison.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    os.environ.setdefault("YOLO_OFFLINE", "true")
    os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".codex-tmp"))
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare-only", action="store_true")
    if not parser.parse_args().compare_only:
        train()
    compare()
