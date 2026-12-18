"""Make editable proposals only for empty Khnh labels. Does not change labels."""
from collections import Counter
import hashlib
from pathlib import Path
import json
from zipfile import ZipFile

from review_khnh import ARCHIVE, AUDIT, DATA, load_metadata


WEIGHTS = DATA.parent / "object-detection-demo/weights/best_yolo26n_assgn2_v6_50e.pt"
OUTPUT = AUDIT / "bbox_workspace" / "v6_proposals.json"


def overlap(a, b):
    x1, y1, x2, y2 = a
    u1, v1, u2, v2 = b
    area = max(0, min(x2, u2) - max(x1, u1)) * max(0, min(y2, v2) - max(y1, v1))
    return area / max(1e-12, (x2-x1)*(y2-y1) + (u2-u1)*(v2-v1) - area)


def main():
    import cv2
    import numpy as np
    import torch
    from ultralytics import YOLO

    rows, _ = load_metadata()
    todo = [r for r in rows if r["stage"] == "empty"]
    if OUTPUT.exists():
        raise FileExistsError(f"Proposals already exist at {OUTPUT}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    model = YOLO(str(WEIGHTS))
    if [str(n).lower() for n in model.names.values()] != ["lighter"]:
        raise ValueError("Expected single-class lighter detector")
    device = 0 if torch.cuda.is_available() else "cpu"
    cv2.setNumThreads(2)
    torch.set_num_threads(4)
    proposals = {}
    print(f"Empty images {len(todo)}, device {device}, model {WEIGHTS.name}", flush=True)
    with ZipFile(ARCHIVE) as z:
        for start in range(0, len(todo), 8):
            batch = todo[start:start+8]
            images = []
            for row in batch:
                image = cv2.imdecode(np.frombuffer(z.read(row["name"]), np.uint8), cv2.IMREAD_COLOR)
                if image is None or list(image.shape[1::-1]) != row["size"]:
                    raise ValueError(row["name"])
                images.append(image)
            results = model.predict(images, imgsz=640, conf=0.28, max_det=100, rect=False,
                                    device=device, save=False, verbose=False)
            for row, result in zip(batch, results, strict=True):
                picks = []
                for box, score in sorted(zip(result.boxes.xyxyn.tolist(), result.boxes.conf.tolist()),
                                         key=lambda item: -item[1]):
                    box = [min(1., max(0., x)) for x in box]
                    if box[0] >= box[2] or box[1] >= box[3]:
                        continue
                    if all(overlap(box, prior["xyxy"]) < .65 for prior in picks):
                        picks.append({"xyxy": box, "confidence": score})
                proposals[row["name"]] = picks
            if start % 200 == 0:
                print(f"{len(proposals)} / {len(todo)}", flush=True)
    payload = dict(weights=WEIGHTS.name, sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),
                   conf=.28, imgsz=640, max_det=100, remove_overlap=.65, proposals=proposals)
    with OUTPUT.open("x", encoding="utf-8") as f:
        json.dump(payload, f)
    print("Images with proposals", sum(bool(v) for v in proposals.values()),
          "total boxes", sum(map(len, proposals.values())))
    print(Counter(n.split("/")[0] for n, v in proposals.items() if v))


if __name__ == "__main__":
    main()
