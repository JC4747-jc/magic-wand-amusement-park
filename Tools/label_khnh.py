"""Local Khnh bounding-box editor. Original images and labels stay in the ZIP."""
from collections import Counter
from contextlib import closing
from io import BytesIO
from queue import Queue, Empty
import sqlite3
from threading import Thread
import tkinter as tk
from tkinter import messagebox, ttk
from zipfile import ZipFile

from PIL import Image, ImageTk

from khnh_boxes import ARCHIVE, WORK, STATUS, SOURCES, Edits, bounded, export_zip, load_sources


class BoxCanvas(tk.Canvas):
    """Store edits in normalized image coordinates, including during pan and zoom."""

    def __init__(self, parent, on_edit, on_select):
        super().__init__(parent, background="#101923", highlightthickness=0, cursor="crosshair",
                         width=450, height=360)
        self.on_edit, self.on_select = on_edit, on_select
        self.image = self.photo = self.drag = self.pan = None
        self.selected = None
        self.boxes = ()
        self.visible = True
        self.zoom = 1.
        self.left = self.top = 0
        self.w = self.h = 1
        self.bind("<Configure>", self.fit)
        self.bind("<Button-1>", self.start)
        self.bind("<B1-Motion>", self.motion)
        self.bind("<ButtonRelease-1>", self.finish)
        self.bind("<MouseWheel>", self.wheel)
        self.bind("<Button-3>", self.start_pan)
        self.bind("<B3-Motion>", self.do_pan)
        self.bind("<ButtonRelease-3>", self.stop_pan)

    def load(self, image, row, boxes):
        self.image, self.row, self.boxes = image, row, boxes
        self.visible = True
        self.selected = None
        self.fit()

    def fit(self, event=None):
        self.drag = self.pan = None
        self.zoom = 1.
        if self.image is None:
            self.delete("all")
            return
        cw, ch = self.winfo_width(), self.winfo_height()
        self.base = max(.0001, min((cw-12)/self.image.width, (ch-12)/self.image.height))
        self.place_image(.5, .5, cw/2, ch/2)

    def place_image(self, u, v, x, y):
        self.w, self.h = [max(1, round(a*self.base*self.zoom)) for a in self.image.size]
        def origin(size, view, pos):
            return (view-size)//2 if size <= view else min(0, max(view-size, round(pos)))
        self.left = origin(self.w, self.winfo_width(), x-u*self.w)
        self.top = origin(self.h, self.winfo_height(), y-v*self.h)
        self.paint()

    def paint(self):
        # Render only the visible part so zooming a large image uses bounded memory.
        x, y = max(0, self.left), max(0, self.top)
        w = min(self.w, self.winfo_width())
        h = min(self.h, self.winfo_height())
        left = max(0, -self.left)
        top = max(0, -self.top)
        iw, ih = self.image.size
        region = (iw*left/self.w, ih*top/self.h, iw*(left+w)/self.w, ih*(top+h)/self.h)
        preview = self.image.resize((w, h), Image.Resampling.BILINEAR, box=region, reducing_gap=2.)
        self.photo = ImageTk.PhotoImage(preview, master=self)
        self.delete("all")
        self.create_image(x, y, image=self.photo, anchor="nw")
        self.redraw()

    def wheel(self, e):
        if self.drag or self.pan or self.image is None:
            return
        u, v = self.point(e)
        self.zoom = max(1., min(12., self.zoom * (1.3 if e.delta > 0 else 1/1.3)))
        self.place_image(u, v, e.x, e.y)

    def start_pan(self, e):
        if self.image and not self.drag:
            self.pan = self.point(e)
            self.configure(cursor="fleur")

    def do_pan(self, e):
        if self.pan:
            self.place_image(*self.pan, e.x, e.y)

    def stop_pan(self, event=None):
        self.pan = None
        self.configure(cursor="crosshair")

    def point(self, e):
        return (min(1., max(0., (e.x-self.left)/self.w)),
                min(1., max(0., (e.y-self.top)/self.h)))

    def pixels(self, box):
        a, b, c, d = box
        return self.left+a*self.w, self.top+b*self.h, self.left+c*self.w, self.top+d*self.h

    def redraw(self, boxes=None):
        self.delete("overlay")
        if not self.visible or self.image is None:
            return
        boxes = self.boxes if boxes is None else boxes
        for i, box in enumerate(boxes):
            x, y, X, Y = self.pixels(box)
            original = box in self.row["initial"]
            color = "#ffb344" if original and self.row["source"] in ("proposal", "check") else "#33e4be"
            if i == self.selected:
                color = "#73b8ff"
            self.create_rectangle(x,y,X,Y, outline="#172932", width=4, tags="overlay")
            self.create_rectangle(x,y,X,Y, outline=color, width=2, tags="overlay")
            label = str(i+1)
            if original and self.row["scores"]:
                score = self.row["scores"][self.row["initial"].index(box)]
                label += f"  {score:.2f}"
            if i == self.selected or len(boxes) <= 15:
                txt = self.create_text(x+2, y-20 if y>=22 else y+2, text=label, fill="#0a192f",
                                       anchor="nw", font=("Segoe UI", 10, "bold"), tags="overlay")
                bg = self.create_rectangle(*self.bbox(txt), fill=color, outline="", tags="overlay")
                self.tag_lower(bg, txt)
            if i == self.selected:
                for px in (x, X):
                    for py in (y, Y):
                        self.create_rectangle(px-4,py-4,px+4,py+4,fill="#ffffff",outline="#172932",tags="overlay")

    def hit(self, e):
        order = list(reversed(range(len(self.boxes))))
        if self.selected in order:
            order.remove(self.selected)
            order.insert(0, self.selected)
        inside = []
        for i in order:
            x, y, X, Y = self.pixels(self.boxes[i])
            if x-5 <= e.x <= X+5 and y-5 <= e.y <= Y+5:
                a = min((0,2), key=lambda t: abs(e.x-(x if t==0 else X)))
                b = min((1,3), key=lambda t: abs(e.y-(y if t==1 else Y)))
                edges = []
                if abs(e.x-(x if a==0 else X)) <= min(6, max(3,(X-x)/3)):
                    edges.append(a)
                if abs(e.y-(y if b==1 else Y)) <= min(6, max(3,(Y-y)/3)):
                    edges.append(b)
                if edges:
                    return i, edges
                if x <= e.x <= X and y <= e.y <= Y:
                    inside.append(((X-x)*(Y-y),i))
        return (min(inside)[1], []) if inside else (None, [])

    def start(self, e):
        self.focus_set()
        if self.image is None or self.pan or not self.visible:
            return
        i, edges = (None, []) if e.state & 1 else self.hit(e)
        if i is None and not (self.left <= e.x <= self.left+self.w and self.top <= e.y <= self.top+self.h):
            return
        self.drag = (self.point(e), i, edges)
        self.selected = i
        self.on_select()
        self.redraw()

    def preview(self, e):
        (x,y), i, edges = self.drag
        u,v = self.point(e)
        if i is None:
            return self.boxes + ((min(x,u),min(y,v),max(x,u),max(y,v)),)
        box = list(self.boxes[i])
        if edges:
            for j in edges:
                box[j] = u if j % 2 == 0 else v
            a,b,c,d = box
            box = (min(a,c),min(b,d),max(a,c),max(b,d))
        else:
            a,b,c,d = box
            dx,dy = min(1-c,max(-a,u-x)),min(1-d,max(-b,v-y))
            box = bounded((a+dx,b+dy,c+dx,d+dy))
        return self.boxes[:i]+(box,)+self.boxes[i+1:]

    def motion(self, e):
        if self.drag:
            self.redraw(self.preview(e))

    def finish(self, e):
        if not self.drag:
            return
        proposed = self.preview(e)
        (x,y), i, edges = self.drag
        self.drag = None
        u,v = self.point(e)
        a,b,c,d = proposed[i if i is not None else -1]
        if (max(abs(x-u)*self.w, abs(y-v)*self.h) >= 2 and
                (c-a)*self.image.width >= 1 and (d-b)*self.image.height >= 1 and
                (i is not None or min((c-a)*self.w, (d-b)*self.h) >= 3)):
            if i is None:
                self.selected = len(proposed)-1
            self.on_edit(proposed)
        self.redraw()

    def cancel(self):
        self.drag = None
        self.stop_pan()
        self.visible = True
        self.selected = None
        self.on_select()
        self.redraw()


class LabelWindow:
    def __init__(self, root, archive, rows, edits, folder=WORK):
        self.root, self.archive, self.rows, self.edits, self.folder = root, archive, rows, edits, folder
        self.history = []
        self.row = self.job = None
        root.title("Khnh  ·  打火机标注")
        root.geometry(f"{min(root.winfo_screenwidth()-45,1400)}x{min(root.winfo_screenheight()-110,900)}")
        root.minsize(900, 680)
        root.configure(bg="#f4f6fa")
        style = ttk.Style(root)
        style.theme_use("clam")
        root.option_add("*Font", ("Microsoft YaHei UI", 10))
        style.configure(".", font=("Microsoft YaHei UI", 10), background="#f4f6fa", foreground="#1c2a41")
        style.configure("TButton", padding=(7,6), background="#ffffff", bordercolor="#d6dce6")
        style.map("TButton", background=[("active","#e4eaf2")])
        style.configure("Save.TButton", background="#116a57", foreground="#ffffff", padding=(8,10))
        style.map("Save.TButton", background=[("active","#0d5649")])
        style.configure("Head.TLabel", font=("Microsoft YaHei UI", 14, "bold"))
        style.configure("Note.TLabel", foreground="#52647d", font=("Microsoft YaHei UI", 9))
        style.configure("Green.TLabel", foreground="#116a57")
        style.configure("TProgressbar", background="#118469", troughcolor="#dfe4eb")
        outer = ttk.Frame(root, padding=12)
        outer.pack(fill="both", expand=True)
        bar = ttk.Frame(outer)
        bar.pack(fill="x", pady=(0,10))
        ttk.Label(bar, text="打火机标注", style="Head.TLabel").pack(side="left", padx=(0,15))
        self.groups = {"all": rows}
        for k in SOURCES:
            group = [r for r in rows if r["source"] == k]
            self.groups[k] = sorted(group, key=lambda r: r["split"]!="train")
        self.groups["v8"] = [r for r in rows if r["v8"]]
        labels = {"all":"全部图片", **SOURCES, "v8":"已纳入 v8"}
        self.group = ttk.Combobox(bar, state="readonly", width=21,
                                  values=[f"{labels[k]}  ({len(v)})" for k,v in self.groups.items()])
        self.group.pack(side="left")
        self.group.bind("<<ComboboxSelected>>", lambda _: self.switch())
        self.goto = ttk.Entry(bar, width=6, justify="center")
        self.goto.pack(side="left", padx=(10,3))
        self.goto.bind("<KeyRelease-Return>", self.jump)
        ttk.Button(bar, text="跳到原图编号",command=self.jump).pack(side="left")
        self.export_btn = ttk.Button(bar, text="导出已确认的 YOLO 包", command=self.export)
        self.export_btn.pack(side="right")
        foot = ttk.Frame(outer)
        foot.pack(side="bottom", fill="x",pady=(9,0))
        self.progress = ttk.Progressbar(foot,maximum=len(rows))
        self.progress.pack(fill="x",pady=(0,7))
        self.counts = ttk.Label(foot)
        self.counts.pack(side="left")
        self.saved = ttk.Label(foot, style="Green.TLabel")
        self.saved.pack(side="right")
        side = ttk.Frame(outer, padding=(14,0,0,0))
        side.pack(side="right", fill="y")
        self.info = ttk.Label(side, style="Head.TLabel")
        self.info.pack(anchor="w")
        self.status = ttk.Label(side)
        self.status.pack(anchor="w",pady=(3,6))
        self.split = ttk.Label(side,style="Note.TLabel")
        self.split.pack(anchor="w")
        def row_buttons(items):
            frame = ttk.Frame(side)
            frame.pack(fill="x",pady=(5,0))
            for text, action in items:
                ttk.Button(frame,text=text,command=action,width=10).pack(side="left",expand=True,fill="x",padx=1)
        row_buttons([("← 上一张",lambda:self.step(-1)),("下一张 →",lambda:self.step(1))])
        ttk.Button(side,text="下一个待处理   N",command=self.next_pending).pack(fill="x",pady=(5,0))
        ttk.Separator(side).pack(fill="x",pady=9)
        self.box_info = ttk.Label(side)
        self.box_info.pack(anchor="w")
        row_buttons([("撤销 Ctrl+Z",self.undo),("删除 Del",self.delete)])
        row_buttons([("清空框",self.clear),("还原初始框",self.reset)])
        row_buttons([("显隐框 B",self.toggle),("适应窗口 F",lambda:self.canvas.fit())])
        ttk.Label(side,text="左键拖出新框，拖框内移动\n拖边角缩放，Shift 拖动补框\n滚轮放大，右键拖动画面",
                  style="Note.TLabel").pack(anchor="w",pady=(7,4))
        ttk.Button(side,text="确认有框并继续   Enter",style="Save.TButton",
                   command=lambda:self.confirm("ok")).pack(fill="x",pady=(5,0))
        ttk.Button(side,text="确认无打火机   0",command=lambda:self.confirm("empty")).pack(fill="x",pady=(5,0))
        row_buttons([("排除 X",lambda:self.confirm("skip")),("退回草稿",self.draft)])
        top = ttk.Frame(outer)
        top.pack(fill="x",pady=(0,6))
        self.pos = ttk.Label(top)
        self.pos.pack(side="left")
        ttk.Label(top,text="橙色待核对   ·   绿色原框或修订框   ·   蓝色选中",style="Note.TLabel").pack(side="right")
        self.canvas = BoxCanvas(outer, self.edit, self.selection)
        self.canvas.pack(fill="both",expand=True)
        for key, action in {
            "<Left>": lambda:self.step(-1), "<Right>":lambda:self.step(1),
            "<KeyRelease-Return>": lambda:self.confirm("ok"), "<KeyRelease-KP_Enter>":lambda:self.confirm("ok"),
            "<Delete>":self.delete, "<Control-z>":self.undo, "<Control-Z>":self.undo,
            "<Escape>":self.canvas.cancel, "b":self.toggle,"f":self.canvas.fit,
            "n":self.next_pending,"<KeyRelease-0>":lambda:self.confirm("empty"),"<KeyRelease-x>":lambda:self.confirm("skip")
        }.items():
            root.bind(key, lambda e, action=action: self.key(e, action))
        saved = edits.resume()
        k, name = saved if saved else ("proposal", None)
        self.group.current(list(self.groups).index(k if self.groups.get(k) else "all"))
        self.switch(name)
        root.after_idle(self.canvas.focus_set)

    def key(self, event, action):
        if event.widget in (self.goto,self.group):
            return
        if event.widget == self.canvas and (event.keysym=="Escape" or not self.canvas.drag):
            action()
            return "break"

    def switch(self,name=None):
        self.source = list(self.groups)[self.group.current()]
        self.queue = self.groups[self.source]
        if not self.queue:
            self.group.current(0)
            return self.switch()
        self.index = next((i for i,r in enumerate(self.queue) if r["name"]==name),0)
        if name is None:
            self.index = next((i for i,r in enumerate(self.queue) if self.pending(r)),0)
        self.show()

    def pending(self,r):
        return self.edits.get(r)[0] in ("new","draft")

    def jump(self, event=None):
        try:
            i = int(self.goto.get())
            if not 0<=i<len(self.rows):
                raise ValueError()
        except ValueError:
            messagebox.showinfo("原图编号", f"请输入 0 到 {len(self.rows)-1} 的原图编号。")
        else:
            self.group.current(0)
            self.switch(self.rows[i]["name"])
        return "break"

    def step(self, delta):
        i=self.index+delta
        if 0<=i<len(self.queue):
            self.index=i
            self.show()
        self.canvas.focus_set()

    def next_pending(self):
        for offset in range(1,len(self.queue)+1):
            i=(self.index+offset)%len(self.queue)
            if self.pending(self.queue[i]):
                if self.index!=i:
                    self.index=i
                    self.show()
                self.canvas.focus_set()
                return
        self.canvas.focus_set()
        messagebox.showinfo("本组已完成", "该组没有待处理图片。可切换到其他组或导出已确认的标注。")

    def show(self):
        row = self.row = self.queue[self.index]
        self.history.clear()
        try:
            with Image.open(BytesIO(self.archive.read(row["name"]))) as src:
                if list(src.size)!=row["size"]:
                    raise ValueError("尺寸与原图记录不符")
                src.draft("RGB",(2400,1800))
                image = src.convert("RGB")
        except (ValueError, OSError, KeyError) as err:
            image = None
            messagebox.showerror("无法加载图片", str(err))
        self.canvas.load(image,row,self.edits.get(row)[1])
        self.edits.remember(self.source,row["name"])
        self.pos.configure(text=f"第 {self.index+1} / {len(self.queue)} 张    ·    {row['size'][0]} × {row['size'][1]}")
        self.info.configure(text=f"原图 #{row['index']}")
        split = {"train":"训练","valid":"验证","test":"测试"}[row["split"]]
        self.split.configure(text=f"{'沿用 v8' if row['v8'] else '原包'}{split}集  ·  类别 lighter")
        self.saved.configure(text="进度保存在本机")
        self.refresh()

    def selection(self):
        i=self.canvas.selected
        detail=f"已选 #{i+1}" if i is not None else "点框选中"
        self.box_info.configure(text=f"共 {len(self.canvas.boxes)} 个框   ·   {detail if self.canvas.visible else '已隐藏'}")
        self.canvas.focus_set()

    def refresh(self):
        status,boxes=self.edits.get(self.row)
        self.status.configure(text=f"{SOURCES[self.row['source']]}  ·  {STATUS[status]}")
        self.canvas.boxes = boxes
        self.canvas.visible = True
        self.canvas.redraw()
        self.canvas.focus_set()
        self.selection()
        counts = Counter(s for s, _ in self.edits.items.values())
        done = counts["ok"]+counts["empty"]+counts["skip"]
        self.progress.configure(value=done)
        pending=sum(map(self.pending,self.queue))
        self.counts.configure(text=f"本组剩余 {pending}   ·   全部完成 {done} / {len(self.rows)}   ·   "
                              f"有框 {counts['ok']}   背景 {counts['empty']}   排除 {counts['skip']}   草稿 {counts['draft']}")

    def save(self,status,boxes,record=True):
        prev=self.edits.get(self.row)
        try:
            self.edits.set(self.row,status,boxes)
        except (sqlite3.Error,ValueError) as err:
            self.canvas.selected=None
            self.refresh()
            messagebox.showerror("保存失败",str(err))
            return False
        if record and prev!=(status,boxes):
            self.history.append(prev)
        self.saved.configure(text="已自动保存")
        self.refresh()
        return True

    def edit(self,boxes):
        if boxes!=self.canvas.boxes:
            self.save("draft",boxes)

    def draft(self):
        if self.canvas.image:
            self.save("draft",self.canvas.boxes)

    def undo(self):
        self.canvas.cancel()
        if self.history and self.save(*self.history[-1],record=False):
            self.history.pop()

    def delete(self):
        i=self.canvas.selected
        if i is not None and self.canvas.visible:
            boxes=self.canvas.boxes
            self.canvas.selected=None
            self.edit(boxes[:i]+boxes[i+1:])
        self.canvas.focus_set()

    def clear(self):
        self.canvas.cancel()
        self.edit(())

    def reset(self):
        self.canvas.cancel()
        self.edit(self.row["initial"])

    def toggle(self):
        self.canvas.selected=None
        self.canvas.visible=not self.canvas.visible
        self.canvas.redraw()
        self.canvas.focus_set()
        self.selection()

    def confirm(self,status):
        if self.canvas.image is None or self.canvas.drag:
            return
        self.canvas.focus_set()
        boxes=self.canvas.boxes
        if status=="ok" and (not boxes or not self.canvas.visible):
            messagebox.showinfo("先检查标注框", "请画好框并按 B 确保框可见。没有打火机时按 0 确认背景。")
            return
        if status=="empty" and boxes:
            messagebox.showinfo("请检查图片", "图片上还有框。确认没有打火机后，先清空框，再按 0。")
            return
        self.canvas.selected=None
        if self.save(status,boxes):
            self.next_pending()

    def export(self):
        if self.job:
            return
        items=self.edits.items.copy()
        counts=Counter(s for s,_ in items.values())
        n=counts["ok"]+counts["empty"]
        if not n:
            messagebox.showinfo("尚未确认", "请先用 Enter 确认有框图片，或用 0 确认背景。")
            return
        if not messagebox.askokcancel("导出已确认的图片",f"全部分组共 {n} 张，其中有框 {counts['ok']} 张、"
                                      f"背景 {counts['empty']} 张。将生成新的 YOLO 压缩包，保留原图和进度。"):
            return
        self.job=Queue()
        self.export_btn.state(["disabled"])
        self.export_btn.configure(text="正在导出…")
        def run():
            try:
                path, splits=export_zip(self.rows,items,self.folder,
                                       lambda i,total:self.job.put(("progress",f"{i} / {total}")))
                self.job.put(("ok",f"已保存到\n{path}\n\n训练 {splits['train']} 张，验证 {splits['valid']} 张，测试 {splits['test']} 张。"))
            except Exception as err:
                self.job.put(("error",str(err)))
        Thread(target=run).start()
        self.root.after(100,self.poll_export)

    def poll_export(self):
        try:
            while True:
                status, msg=self.job.get_nowait()
                if status=="progress":
                    self.export_btn.configure(text="正在导出  "+msg)
                else:
                    self.job=None
                    self.export_btn.configure(text="导出已确认的 YOLO 包")
                    self.export_btn.state(["!disabled"])
                    if status=="ok":
                        messagebox.showinfo("导出完成",msg)
                    else:
                        messagebox.showerror("导出失败",msg)
                    return
        except Empty:
            self.root.after(100,self.poll_export)


def main():
    WORK.mkdir(exist_ok=True)
    with ZipFile(ARCHIVE) as archive, closing(sqlite3.connect(WORK/"labels.sqlite3")) as db:
        rows=load_sources(archive)
        root=tk.Tk()
        LabelWindow(root,archive,rows,Edits(db))
        root.mainloop()


if __name__=="__main__":
    main()
