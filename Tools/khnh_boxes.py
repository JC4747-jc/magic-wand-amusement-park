"""Read-only Khnh source data, resumable per-image edits and YOLO export."""
from collections import Counter
from datetime import datetime
import json
import math
from pathlib import Path
import sqlite3
from zipfile import ZipFile, ZIP_DEFLATED

from review_khnh import AUDIT, ARCHIVE, load_metadata

WORK = AUDIT / "bbox_workspace"
STATUS = {"new": "待复核", "draft": "草稿", "ok": "已确认", "empty": "已确认背景", "skip": "已排除"}
SOURCES = {"proposal": "v6 候选框", "blank": "空标签 · 无候选框", "existing": "已有原框", "check": "原标注异常"}


def bounded(box):
    if len(box) != 4 or not all(math.isfinite(x) for x in box):
        raise ValueError("坐标无效")
    return tuple(min(1., max(0., x)) for x in box)


def source_box(values):
    if len(values) == 4:
        x, y, w, h = values
        return bounded((x-w/2, y-h/2, x+w/2, y+h/2))
    if len(values) >= 6 and len(values) % 2 == 0:
        xs, ys = values[::2], values[1::2]
        return bounded((min(xs), min(ys), max(xs), max(ys)))
    raise ValueError("未知的标注格式")


def yolo_text(boxes):
    lines = []
    for box in boxes:
        x, y, x2, y2 = bounded(box)
        if tuple(box) != (x, y, x2, y2) or x2 <= x or y2 <= y:
            raise ValueError("框越界或尺寸无效")
        fields = ((x+x2)/2, (y+y2)/2, x2-x, y2-y)
        lines.append("0 " + " ".join(f"{n:.10f}" for n in fields) + "\n")
    return "".join(lines)


def load_sources(archive, folder=WORK):
    rows, v8 = load_metadata()
    path = folder / "v6_proposals.json"
    proposals = json.loads(path.read_text(encoding="utf-8"))["proposals"] if path.exists() else {}
    members = set(archive.namelist())
    if {r["name"] for r in rows} != {n for n in members if "/images/" in n and not n.endswith("/")}:
        raise ValueError("图片清单与压缩包不一致，请检查 Khnh 数据源。")
    for row in rows:
        name = row["name"]
        row["split"] = v8.get(name, name.split("/")[0])
        row["v8"] = name in v8
        row["scores"] = []
        if row["stage"] == "empty":
            picks = proposals.get(name, [])
            row["source"] = "proposal" if picks else "blank"
            boxes = [bounded(p["xyxy"]) for p in picks]
            row["scores"] = [p["confidence"] for p in picks]
        elif row["issues"]:
            # Recover slight overflows and the mixed polygon/box image for review only.
            member = name.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
            row["source"] = "check"
            boxes = []
            for line in archive.read(member).splitlines():
                if line.strip():
                    category, *values = map(float, line.split())
                    if category != 0:
                        raise ValueError(f"未知类别 {name}")
                    boxes.append(source_box(values))
        else:
            row["source"] = "existing"
            boxes = [source_box(b) for b in row["boxes"]]
        yolo_text(boxes)
        row["initial"] = tuple(boxes)
    return rows


class Edits:
    def __init__(self, db):
        self.db = db
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS edits(name TEXT PRIMARY KEY, status TEXT, boxes TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS view(id INTEGER PRIMARY KEY, source TEXT, name TEXT)")
        self.items = {name: (status, tuple(map(tuple, json.loads(boxes))))
                      for name, status, boxes in db.execute("SELECT name,status,boxes FROM edits")}

    def get(self, row):
        return self.items.get(row["name"], ("new", row["initial"]))

    def set(self, row, status, boxes):
        boxes = tuple(map(tuple, boxes))
        if status not in STATUS or (status == "ok" and not boxes) or (status == "empty" and boxes):
            raise ValueError("需要有框才能确认目标，无框才能确认背景。")
        yolo_text(boxes)
        name = row["name"]
        with self.db:
            if status == "new":
                self.db.execute("DELETE FROM edits WHERE name=?", (name,))
            else:
                self.db.execute("INSERT OR REPLACE INTO edits VALUES(?,?,?)",
                                (name, status, json.dumps(boxes)))
        if status == "new":
            self.items.pop(name, None)
        else:
            self.items[name] = (status, boxes)

    def remember(self, source, name):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO view VALUES(1,?,?)", (source, name))

    def resume(self):
        return self.db.execute("SELECT source,name FROM view WHERE id=1").fetchone()


def export_zip(rows, edits, destination, progress=None, source=ARCHIVE):
    """A snapshot of confirmed images. Incomplete exports never get the final name."""
    selected = [(r, *edits[r["name"]]) for r in rows
                if r["name"] in edits and edits[r["name"]][0] in ("ok", "empty")]
    if not selected:
        raise ValueError("还没有确认过的图片。")
    split_counts = Counter()
    dest = destination / ("Khnh-reviewed-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".zip")
    partial = dest.with_suffix(".partial")
    manifest = []
    with ZipFile(source) as archive, ZipFile(partial, "x") as out:
        for i, (row, status, boxes) in enumerate(selected, 1):
            if (status == "ok") != bool(boxes):
                raise ValueError(row["name"])
            name, split = row["name"], row["split"]
            stem = Path(name).stem
            if split not in ("train", "valid", "test") or not stem:
                raise ValueError(name)
            image = f"{split}/images/{stem}.jpg"
            if image in out.NameToInfo:
                raise ValueError(f"文件名重复 {stem}")
            out.writestr(image, archive.read(name))
            out.writestr(f"{split}/labels/{stem}.txt", yolo_text(boxes), compress_type=ZIP_DEFLATED)
            manifest.append(dict(index=row["index"], original=name, exported=image, v8=row["v8"],
                                 status=status, count=len(boxes), source=row["source"]))
            split_counts[split] += 1
            if progress and (i % 25 == 0 or i == len(selected)):
                progress(i, len(selected))
        out.writestr("review.json", json.dumps(manifest, ensure_ascii=False, indent=2), compress_type=ZIP_DEFLATED)
        out.writestr("README.dataset.txt", archive.read("README.dataset.txt") +
                     b"\nReviewed bounding boxes and explicit backgrounds. See review.json for split mapping.\n")
        yaml = "train: train/images\nval: valid/images\ntest: test/images\nnc: 1\nnames: [lighter]\n"
        out.writestr("data.yaml", yaml)
        for split in ("train", "valid", "test"):
            if not split_counts[split]:
                for kind in ("images", "labels"):
                    out.mkdir(f"{split}/{kind}/")
    partial.rename(dest)
    return dest, split_counts
