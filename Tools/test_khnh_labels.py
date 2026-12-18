"""Integration tests for the Khnh editor. All writes use a temporary directory."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from khnh_boxes import ARCHIVE, Edits, export_zip, load_sources, source_box, yolo_text
from label_khnh import LabelWindow


class EditorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = ZipFile(ARCHIVE)
        cls.addClassCleanup(cls.archive.close)
        cls.rows = load_sources(cls.archive)

    def setUp(self):
        # Test the atomic rename on the same volume used for real exports.
        folder = TemporaryDirectory(dir=ARCHIVE.parent, prefix="khnh-test-")
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db = sqlite3.connect(self.folder / "test.sqlite3")
        self.addCleanup(self.db.close)
        self.store = Edits(self.db)

    def test_source_and_box_conversion(self):
        self.assertEqual(len(self.rows), 5183)
        self.assertEqual(sum(r["source"] == "existing" for r in self.rows), 3038)
        self.assertEqual(sum(r["source"] == "check" for r in self.rows), 14)
        self.assertEqual(len(self.rows[614]["initial"]), 2)
        for r in self.rows:
            for old, line in zip(r["initial"], yolo_text(r["initial"]).splitlines(), strict=True):
                c, *coords = map(float, line.split())
                self.assertEqual(c, 0)
                for a, b in zip(old, source_box(coords)):
                    self.assertAlmostEqual(a, b, places=8)
        with self.assertRaises(ValueError):
            yolo_text([(0,.1,.5,1.1)])

    def test_resume_and_export_only_confirmed(self):
        first = next(r for r in self.rows if r["v8"] and r["split"] != r["name"].split("/")[0])
        blank = next(r for r in self.rows if not r["initial"])
        self.store.set(first, "ok", first["initial"])
        self.store.set(blank, "empty", ())
        self.store.set(self.rows[614], "draft", self.rows[614]["initial"])
        self.store.set(self.rows[0], "skip", self.rows[0]["initial"])
        self.store.remember("all", blank["name"])
        with closing(sqlite3.connect(self.folder / "test.sqlite3")) as db:
            other = Edits(db)
            self.assertEqual(other.items, self.store.items)
            self.assertEqual(other.resume(), ("all", blank["name"]))
            dest, counts = export_zip(self.rows, other.items, self.folder)
        self.assertEqual(sum(counts.values()), 2)
        with ZipFile(dest) as package:
            self.assertIsNone(package.testzip())
            records = json.loads(package.read("review.json"))
            self.assertEqual(len(records), 2)
            for r in records:
                self.assertEqual(package.read(r["exported"]), self.archive.read(r["original"]))
                path = r["exported"].replace("/images/", "/labels/").replace(".jpg", ".txt")
                self.assertEqual(bool(package.read(path)), r["status"] == "ok")
                self.assertEqual(r["exported"].split("/")[0], self.rows[r["index"]]["split"])
        with self.assertRaises(ValueError):
            self.store.set(first, "empty", first["initial"])
        with self.assertRaises(ValueError):
            self.store.set(first, "ok", ())

    @patch("label_khnh.messagebox.showinfo")
    def test_edit_undo_and_reopen(self, info):
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        app = LabelWindow(root, self.archive, self.rows, self.store, self.folder)
        root.update_idletasks()
        canvas = app.canvas
        canvas.winfo_width = lambda: 800
        canvas.winfo_height = lambda: 600
        app.group.current(list(app.groups).index("blank"))
        app.switch()
        row = app.row
        self.assertFalse(canvas.boxes)
        app.confirm("ok")
        info.assert_called_once()
        self.assertNotIn(row["name"], self.store.items)

        def point(x, y, state=0):
            return SimpleNamespace(x=canvas.left+x*canvas.w, y=canvas.top+y*canvas.h, state=state)

        def drag(a, b):
            canvas.start(a)
            canvas.motion(b)
            canvas.finish(b)

        drag(point(.7,.8), point(.2,.3))
        original = canvas.boxes
        self.assertEqual(len(original), 1)
        self.assertEqual(self.store.get(row), ("draft", original))
        drag(point(.2,.3), point(-.2,.12))
        self.assertAlmostEqual(canvas.boxes[0][0], 0)
        self.assertAlmostEqual(canvas.boxes[0][1], .12)
        app.undo()
        self.assertEqual(canvas.boxes, original)
        drag(point(.4,.5), point(.5,.6))
        self.assertAlmostEqual(canvas.boxes[0][0], .3)
        drag(point(.35,.45,1), point(.51,.57))
        self.assertEqual(len(canvas.boxes), 2)
        app.delete()
        self.assertEqual(len(canvas.boxes), 1)
        app.undo()
        self.assertEqual(len(canvas.boxes), 2)
        canvas.wheel(SimpleNamespace(x=250,y=320,delta=120))
        canvas.start_pan(point(.6,.4))
        canvas.do_pan(point(.5,.6))
        canvas.stop_pan()
        self.assertGreater(canvas.zoom,1)
        saved = canvas.boxes
        app.confirm("empty")
        self.assertEqual(self.store.get(row)[0], "draft")
        app.confirm("ok")
        self.assertNotEqual(app.row, row)
        app.step(-1)
        self.assertEqual(self.store.get(row), ("ok",saved))
        app.clear()
        app.confirm("empty")
        self.assertEqual(self.store.get(row), ("empty",()))
        app.goto.insert(0,"614")
        app.jump()
        self.assertEqual(app.row["index"],614)
        self.assertEqual(len(canvas.boxes),2)
        app.clear()
        app.reset()
        self.assertEqual(canvas.boxes, app.row["initial"])
        self.assertEqual(self.store.resume(), ("all", app.row["name"]))


if __name__ == "__main__":
    unittest.main()
