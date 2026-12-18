"""Local image review for the Khnh lighter dataset."""
from collections import Counter
from contextlib import closing
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from zipfile import ZipFile

from PIL import Image, ImageTk


DATA = Path(__file__).resolve().parents[1] / "Find lighter"
AUDIT = DATA / "audit_khnh"
ARCHIVE = DATA / "Khnh_v8_source.zip"
DECISIONS = {
    "keep": "保留",
    "reject": "排除",
    "relabel": "需要修标",
    "background": "确认无打火机",
}
STAGES = {
    "review": "通过初筛",
    "empty": "空标签",
    "sequence_similarity": "来源内疑似相似",
    "previous_similarity": "与历史数据疑似相似",
    "invalid_or_polygon": "标注格式或坐标异常",
}


class ReviewStore:
    def __init__(self, connection):
        self.connection = connection
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS decisions ("
                "image TEXT PRIMARY KEY, decision TEXT NOT NULL)"
            )

    def load(self):
        return dict(self.connection.execute("SELECT image, decision FROM decisions"))

    def set(self, image, decision):
        with self.connection:
            if decision is None:
                self.connection.execute("DELETE FROM decisions WHERE image = ?", (image,))
            else:
                self.connection.execute(
                    "INSERT INTO decisions VALUES (?, ?) "
                    "ON CONFLICT(image) DO UPDATE SET decision = excluded.decision",
                    (image, decision),
                )


class ReviewWindow:
    def __init__(self, root, archive, rows, v8, store):
        self.root = root
        self.archive = archive
        self.rows = rows
        self.v8 = v8
        self.store = store
        self.decisions = store.load()
        self.queue = []
        self.position = 0
        self.image = None
        self.photo = None

        root.title("Khnh 打火机 · 数据复核")
        root.geometry("1200x850")
        root.minsize(820, 600)
        style = ttk.Style(root)
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 17, "bold"))
        style.configure("Info.TLabel", font=("Microsoft YaHei UI", 10))

        frame = ttk.Frame(root, padding=(18, 14))
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Khnh 打火机数据复核", style="Title.TLabel").pack(anchor="w")
        controls = ttk.Frame(frame, padding=(0, 12, 0, 7))
        controls.pack(fill="x")

        self.groups = {
            "未纳入 v8 的初筛候选": lambda row: row["stage"] == "review" and row["name"] not in v8,
            "已纳入 v8": lambda row: row["name"] in v8,
            "空标签": lambda row: row["stage"] == "empty",
            "疑似相似": lambda row: row["stage"] in {"sequence_similarity", "previous_similarity"},
            "标注格式或坐标异常": lambda row: row["stage"] == "invalid_or_polygon",
            "全部图片": lambda row: True,
        }
        self.filters = {"全部状态": None, "待复核": "", **{label: key for key, label in DECISIONS.items()}}
        self.group = self.add_filter(controls, "图片范围", self.groups, 23)
        self.filter = self.add_filter(controls, "筛选结果", self.filters, 15)
        self.show_boxes = tk.BooleanVar(value=True)
        ttk.Checkbutton(controls, text="显示标注框 (B)", variable=self.show_boxes,
                        command=self.draw).pack(side="left", padx=12)

        self.info = ttk.Label(frame, style="Info.TLabel")
        self.info.pack(fill="x")
        self.canvas = tk.Canvas(frame, background="#131921", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, pady=9)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        self.progress = ttk.Label(frame, style="Info.TLabel")
        self.progress.pack(fill="x", pady=(0, 8))

        actions = ttk.Frame(frame)
        actions.pack(fill="x")
        self.previous = ttk.Button(actions, text="← 上一张", command=lambda: self.move(-1))
        self.previous.pack(side="left", padx=(0, 4))
        self.next = ttk.Button(actions, text="下一张 →", command=lambda: self.move(1))
        self.next.pack(side="left", padx=(0, 8))
        self.decision_buttons = []
        for number, (decision, label) in enumerate(DECISIONS.items(), 1):
            button = ttk.Button(actions, text=f"{number}  {label}",
                                command=lambda key=decision: self.choose(key))
            button.pack(side="left", padx=(0, 4))
            self.decision_buttons.append(button)
            root.bind(str(number), lambda event, key=decision: self.shortcut(event, lambda: self.choose(key)))
        clear = ttk.Button(actions, text="撤销标记", command=lambda: self.choose(None))
        clear.pack(side="left")
        self.decision_buttons.append(clear)
        ttk.Button(actions, text="导出筛选结果", command=self.export).pack(side="right")

        root.bind("<Left>", lambda event: self.shortcut(event, lambda: self.move(-1)))
        root.bind("<Right>", lambda event: self.shortcut(event, lambda: self.move(1)))
        root.bind("<KeyPress-b>", lambda event: self.shortcut(event, self.toggle_boxes))
        root.bind("<KeyPress-B>", lambda event: self.shortcut(event, self.toggle_boxes))
        self.refresh_queue()

    def add_filter(self, parent, label, options, width):
        ttk.Label(parent, text=label).pack(side="left", padx=(0, 5))
        selection = ttk.Combobox(parent, values=list(options), width=width, state="readonly")
        selection.current(0)
        selection.pack(side="left", padx=(0, 12))
        selection.bind("<<ComboboxSelected>>", lambda event: self.refresh_queue())
        return selection

    def shortcut(self, event, action):
        if not isinstance(event.widget, ttk.Combobox):
            action()
            return "break"

    def toggle_boxes(self):
        self.show_boxes.set(not self.show_boxes.get())
        self.draw()

    def refresh_queue(self):
        include = self.groups[self.group.get()]
        status = self.filters[self.filter.get()]
        self.group_rows = [row for row in self.rows if include(row)]
        self.queue = [row for row in self.group_rows
                      if status is None or self.decisions.get(row["name"], "") == status]
        self.position = next(
            (i for i, row in enumerate(self.queue) if row["name"] not in self.decisions), 0
        )
        self.show_image()

    def move(self, step):
        if 0 <= self.position + step < len(self.queue):
            self.position += step
            self.show_image()

    def choose(self, decision):
        if not self.queue or self.image is None:
            return
        row = self.queue[self.position]
        name = row["name"]
        if decision == "keep" and (not row["boxes"] or row["issues"]):
            messagebox.showinfo("需要复核标注", "这张图的标注缺失或存在异常。有打火机时请选择「需要修标」。")
            return
        if decision == "background" and row["boxes"]:
            messagebox.showinfo("已有标注框", "这张图已有标注框。如果框标错了，请选择「需要修标」或「排除」。")
            return
        try:
            self.store.set(name, decision)
        except sqlite3.Error as error:
            messagebox.showerror("保存失败", str(error))
            return
        if decision is None:
            self.decisions.pop(name, None)
        else:
            self.decisions[name] = decision

        status = self.filters[self.filter.get()]
        if status is not None and (decision or "") != status:
            self.queue.pop(self.position)
            self.position = min(self.position, max(0, len(self.queue) - 1))
        elif decision is not None and self.position + 1 < len(self.queue):
            self.position += 1
        self.show_image()

    def show_image(self):
        self.image = None
        self.boxes = []
        if self.queue:
            row = self.queue[self.position]
            name = row["name"]
            split = f" · v8 {self.v8[name]}" if name in self.v8 else ""
            status = DECISIONS.get(self.decisions.get(name), "待复核")
            stage = STAGES.get(row["stage"], row["stage"])
            self.info.config(text=f"{self.position + 1} / {len(self.queue)}  ·  原图编号 {row['index']}  ·  "
                                  f"{stage}{split}  ·  {status}\n{name}")
            try:
                with Image.open(BytesIO(self.archive.read(name))) as image:
                    self.image = image.convert("RGB")
                self.boxes = row["boxes"]
            except (OSError, KeyError) as error:
                self.info.config(text=f"图片读取失败  ·  {name}\n{error}")
        else:
            self.info.config(text="当前范围没有符合条件的图片")

        counts = Counter(self.decisions.get(row["name"]) for row in self.group_rows)
        counts_text = "  ·  ".join(f"{label} {counts[key]}" for key, label in DECISIONS.items())
        self.progress.config(text=f"当前范围 {len(self.group_rows)} 张  ·  待复核 {counts[None]}  ·  "
                                  f"{counts_text}  ·  自动保存")
        self.previous.state(["!disabled"] if self.position > 0 else ["disabled"])
        self.next.state(["!disabled"] if self.position + 1 < len(self.queue) else ["disabled"])
        for button in self.decision_buttons:
            button.state(["!disabled"] if self.image is not None else ["disabled"])
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if self.image is None:
            self.photo = None
            self.canvas.create_text(width / 2, height / 2, text="没有可显示的图片", fill="#d4dde8")
            return
        if width < 4 or height < 4:
            return
        scale = min((width - 4) / self.image.width, (height - 4) / self.image.height)
        image_width, image_height = (max(1, round(value * scale)) for value in self.image.size)
        left, top = (width - image_width) / 2, (height - image_height) / 2
        resized = self.image.resize((image_width, image_height), Image.Resampling.BILINEAR)
        self.photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(left, top, image=self.photo, anchor="nw")
        if self.show_boxes.get():
            for x, y, w, h in self.boxes:
                self.canvas.create_rectangle(left + (x - w / 2) * image_width,
                                             top + (y - h / 2) * image_height,
                                             left + (x + w / 2) * image_width,
                                             top + (y + h / 2) * image_height,
                                             outline="#ff553e", width=2)

    def export(self):
        decisions = self.store.load()
        if not decisions:
            messagebox.showinfo("导出筛选结果", "标记至少一张图片后即可导出。")
            return
        entries = [dict(index=row["index"], image=row["name"], decision=decisions[row["name"]],
                        v8_split=self.v8.get(row["name"])) for row in self.rows if row["name"] in decisions]
        path = AUDIT / "review_decisions.json"
        payload = dict(source=ARCHIVE.name, decision_labels=DECISIONS, images=entries)
        try:
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as error:
            messagebox.showerror("导出失败", str(error))
            return
        messagebox.showinfo("已导出", f"已导出 {len(entries)} 张图片的筛选结果\n{path}")


def load_metadata():
    rows = json.loads((AUDIT / "staging.json").read_text(encoding="utf-8"))["images"]
    v8_manifest = json.loads((DATA / "detect_merged_v8_khnh/preparation.json").read_text(encoding="utf-8"))
    v8 = {entry["original"]: entry["split"] for entry in v8_manifest["manifest"]}
    for index, row in enumerate(rows):
        row["index"] = index
    return rows, v8


def main():
    rows, v8 = load_metadata()
    with ZipFile(ARCHIVE) as archive, closing(sqlite3.connect(AUDIT / "manual_review.sqlite3")) as connection:
        root = tk.Tk()
        ReviewWindow(root, archive, rows, v8, ReviewStore(connection))
        root.mainloop()


if __name__ == "__main__":
    main()
