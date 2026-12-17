"""Count box sizes at a common longest edge of 640 px. No image resampling."""
import csv
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from prepare_field_labels_20261217 import NAMES, digest, require


def audit(path, expected, out):
    require(digest(path.read_bytes()) == expected, path)
    stats = defaultdict(list)
    counts = Counter()
    ids = set()
    with ZipFile(path) as z:
        index = json.loads(z.read("index.json"))
        active = set(index["counts"])
        require(active in (set(NAMES), set(NAMES) - {"lighter"}), active)
        require({r["profile"] for r in index["records"]} == active, "profile mismatch")
        require({p.split("/")[0] for p in z.namelist() if p.endswith("/data.yaml")} == active,
                "unexpected profile metadata")
        for r in index["records"]:
            profile, split = r["profile"], r["split"]
            require(split in ("train", "valid", "test"), split)
            key = (profile, split)
            require((profile, r["id"]) not in ids, r["id"])
            ids.add((profile, r["id"]))
            image, label = z.read(r["image"]), z.read(r["label"])
            require(digest(image) == r["image_sha256"] and digest(label) == r["label_sha256"], key)
            with Image.open(io.BytesIO(image)) as im:
                width, height = im.size
            scale = 640 / max(width, height)
            counts[key] += 1
            counts[key + ("background",)] += int(not label.strip())
            lines = label.splitlines()
            require(len(lines) == len(r["classes"]), key)
            for cls, line in zip(r["classes"], lines):
                code, x, y, w, h = map(float, line.split())
                require(code == NAMES[profile].index(cls) and w > 0 and h > 0, r["id"])
                require(w/2-1e-6 <= x <= 1-w/2+1e-6 and h/2-1e-6 <= y <= 1-h/2+1e-6, r["id"])
                dx, dy = w*width*scale, h*height*scale
                stats[key + (cls,)].append((r["id"], dx*dy, min(dx, dy)))
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["profile","split","class","images_with_class","boxes","area_lt_32sq",
                     "images_lt_32sq","area_32sq_to_lt_96sq","area_ge_96sq","short_side_lt_16","min_sqrt_area_px","min_id"])
    for profile, names in NAMES.items():
        if profile not in active:
            continue
        for split in ("train","valid","test"):
            key = (profile, split)
            ref = index["counts"][profile][split]
            require(counts[key] == ref["images"] and counts[key+("background",)] == ref["backgrounds"], key)
            for cls in names:
                items = stats[key + (cls,)]
                require(len(items) == ref["boxes"].get(cls, 0), cls)
                small = [i for i, a, _ in items if a < 32**2]
                medium = sum(32**2 <= a < 96**2 for _, a, _ in items)
                minimum = min(items, key=lambda t:t[1]) if items else None
                writer.writerow([profile,split,cls,len({i for i,_,_ in items}),len(items),
                                 len(small),len(set(small)),medium,len(items)-len(small)-medium,
                                 sum(s < 16 for _,_,s in items),
                                 round(math.sqrt(minimum[1]),2) if minimum else "", minimum[0] if minimum else ""])
    out.write_bytes(buf.getvalue().encode())
    print(len(ids),sum(map(len,stats.values())),digest(out.read_bytes()))


if __name__ == "__main__":
    audit(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))

