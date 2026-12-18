"""Review a separate Khnh modern-pocket-lighter snapshot without changing the source edits."""
from contextlib import closing
import json
import sqlite3
import tkinter as tk
from zipfile import ZipFile

from khnh_boxes import ARCHIVE, WORK, Edits, load_sources, yolo_text
import label_khnh


FOLDER = WORK / "modern_v1"
GROUPS = {
    "photo": "有框照片",
    "video": "有框视频帧",
    "hold": "留空 · 优先复查",
    "unboxed": "留空 · 其余图片",
}


def modern_rows(archive, folder=FOLDER):
    snapshot = json.loads((folder / "annotations.json").read_text(encoding="utf-8"))
    rows = load_sources(archive)
    for row, item in zip(rows, snapshot["images"], strict=True):
        if (row["name"], row["index"], row["sha"]) != (
            item["original"], item["index"], item["sha256_bgr_pixels"]
        ):
            raise ValueError("现代款标注与原始图片不匹配")
        boxes = tuple(map(tuple, item["boxes"]))
        state = item["state"]
        if state not in GROUPS or bool(boxes) != (state in ("photo", "video")):
            raise ValueError(f"标注分组与框数不符 #{row['index']}")
        yolo_text(boxes)
        row.update(source=state, initial=boxes, scores=(), split=item["split"])
    return rows


class ModernWindow(label_khnh.LabelWindow):
    def show(self):
        super().show()
        self.split.configure(text=f"本次分组 {self.row['split']}  ·  类别 lighter")


def main():
    with ZipFile(ARCHIVE) as archive:
        rows = modern_rows(archive)
        with closing(sqlite3.connect(FOLDER / "review.sqlite3")) as db:
            edits = Edits(db)
            if edits.resume() is None:
                first = next(r for r in rows if r["source"] == "photo" and r["split"] == "train")
                edits.remember("photo", first["name"])
            label_khnh.SOURCES = GROUPS
            root = tk.Tk()
            window = ModernWindow(root, archive, rows, edits, folder=FOLDER)
            root.title("Khnh  ·  现代塑料口袋打火机  ·  独立复核")
            window.export_btn.configure(text="仅导出手动确认项")
            root.mainloop()


if __name__ == "__main__":
    main()
