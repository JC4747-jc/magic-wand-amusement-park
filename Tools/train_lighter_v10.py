"""Build an isolated single-class dataset and fine-tune from the frozen V9 checkpoint."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import os
import shutil
from zipfile import ZipFile

import cv2
import yaml

from audit_makeup_v1 import DATA, OLD, OUT as AUDIT, PT, ROOT, SHA, SPLITS, ZIP
from select_makeup_v1 import read, nearest_hash

RUNS = DATA / "runs/detect"
RUN = RUNS / "lighter-yolo26n-makeup-v10-20e"
OUT = DATA / "detect_merged_v10_makeup"
V9_RUN = RUNS / "lighter-yolo26n-modern-v9-35e"
EPOCHS = 20
SOURCE_SHA = "d7107f250c72e3b1f5d5291943a40b8231e8439890412cfb7be1b86d27f8e80a"
# Zero-based IDs in this exact archive, ordered by split then filename, after visual inspection.
TRAIN = [
    499,3680,2867,539,2929,3097,3415,4082,2466,3253,610,875,1565,3059,512,458,
    3295,3645,3360,1297,4055,4339,771,3519,2855,2445,905,947,334,3649,
    3170,317,3149,795,2832,2185,3755,2486,1583,3590,2652,3872,667,367,863,
    3748,4016,3528,2961,2726,3876,694,867,3100,4365,3479,877,955,711,503,2737,
    1202,3532,482,564,3547,4018,2975,383,3581,212,3690,1234,4199,201,
    2993,3307,3835,2983,3126,3431,950,238,3393,3853,41,2703,670,2997,4369,
    393,3016,13,3371,3672,805,2625,3312,1380,4336,
]
VALID = [
    4584,4472,4714,4746,4438,4394,4751,4621,4425,4439,4408,4533,4670,4387,4707,
    4451,4415,4405,4778,4440,4548,4705,4509,4673,4727,4474,4644,4647,4471,4606,
]
# Keep source test views apart from training. Remove repeated shots of the same arrangement.
TEST_SKIP = {4834,4867,4887,4910,4944,4967,4988,4999,5001}
TEST = [i for i in range(4797,5006) if i not in TEST_SKIP]
PARTS = {"train":TRAIN,"valid":VALID,"test":TEST}
os.environ.setdefault("YOLO_OFFLINE", "true")
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT/".codex-tmp"))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def negative(split, i):
    return OUT/split/"images"/f"makeup_neg_{i:04d}.jpg"


def write_list(file, paths):
    file.write_text("".join(p.as_posix()+"\n" for p in paths),encoding="utf-8")


def prepare():
    if OUT.exists():
        raise FileExistsError(OUT)
    meta = json.loads((AUDIT/"scan.json").read_bytes())["summary"]
    assert sha(ZIP)==meta["zip_sha256"]==SOURCE_SHA
    assert sha(PT)==meta["v9_sha256"]==SHA==sha(V9_RUN/"weights/best.pt")
    assert yaml.safe_load((OLD/"data.yaml").read_bytes())["names"]==["lighter"]
    rows = read()
    pool = json.loads((AUDIT/"pool.json").read_bytes())
    similar = json.loads((AUDIT/"similar.json").read_bytes())
    assert set(TRAIN).issubset(pool["pool"]) and set(VALID).issubset(pool["valid"])
    assert set(TEST)==set(pool["test"])-TEST_SKIP
    assert all(str(i) not in similar and rows[i]["score"]>=.28 for i in TRAIN)
    chosen = [rows[i] for i in TRAIN+VALID+TEST]
    assert len(chosen)==len({r["group"] for r in chosen})==len({r["sha256"] for r in chosen})==330
    for s,ids in PARTS.items():
        others = [r for r in chosen if r["split"]!=s]
        assert all(rows[i]["split"]==s and rows[i]["original"] for i in ids)
        assert all(d>10 for d,j in nearest_hash([rows[i] for i in ids],others).values())
    OUT.mkdir()
    counts = {}
    manifest = []
    digests = {}
    pixels = {r["sha256"] for r in chosen}
    with ZipFile(ZIP) as z:
        for s,expected in zip(SPLITS,(1099,241,140)):
            for kind in ("images","labels"):
                (OUT/s/kind).mkdir(parents=True)
            originals = sorted((OLD/s/"images").glob("*.jpg"))
            assert len(originals)==expected
            for p in originals:
                lab = OLD/s/"labels"/(p.stem+".txt")
                assert lab.read_bytes().strip()
                assert hashlib.sha256(cv2.imread(str(p))).hexdigest() not in pixels
                shutil.copyfile(p,OUT/s/"images"/p.name)
                shutil.copyfile(lab,OUT/s/"labels"/lab.name)
            for i in PARTS[s]:
                r = rows[i]
                p = negative(s,i)
                p.write_bytes(z.read(r["path"]))
                assert hashlib.sha256(cv2.imread(str(p))).hexdigest()==r["sha256"]
                (OUT/s/"labels"/(p.stem+".txt")).write_bytes(b"")
                manifest.append(dict(id=i,split=s,image=p.name,source=r["path"],group=r["group"],
                                     closest_original_class=r["cat"],iou=r["match"],v9_score=r["score"],
                                     sha256=sha(p)))
            files = sorted((OUT/s/"images").glob("*.jpg"))
            labels = sorted((OUT/s/"labels").glob("*.txt"))
            assert [f.stem for f in files]==[f.stem for f in labels]
            for p in files:
                assert digests.setdefault(sha(p),s)==s
            counts[s] = dict(positive=expected,negative=sum(not p.stat().st_size for p in labels),total=len(files))
            assert counts[s]["negative"]==len(PARTS[s])
            write_list(OUT/f"{s}_neg.txt",[negative(s,i) for i in PARTS[s]])
            write_list(OUT/f"{s}_pos.txt",[p for p in files if not p.name.startswith("makeup_neg_")])
    for name in ("README.dataset.txt","README.roboflow.txt"):
        shutil.copyfile(AUDIT/("source_"+name),OUT/("makeup_"+name))
    config = dict(path=OUT.as_posix(),train="train/images",val="valid/images",test="test/images",
                  nc=1,names=["lighter"])
    (OUT/"data.yaml").write_text(yaml.safe_dump(config,sort_keys=False),encoding="utf-8")
    for subset in ("old","freeze","assgn2","modern"):
        paths = [OUT/"test/images"/line.replace(chr(92),"/").split("/")[-1]
                 for line in (OLD/f"{subset}_test.txt").read_text().splitlines() if line]
        assert all(p.is_file() for p in paths)
        write_list(OUT/f"{subset}_test.txt",paths)
    with (OUT/"manifest.csv").open("w",newline="",encoding="utf-8-sig") as file:
        writer=csv.DictWriter(file,fieldnames=list(manifest[0]))
        writer.writeheader()
        writer.writerows(manifest)
    summary = dict(archive=meta,base=SHA,counts=counts,source_test_removed=sorted(TEST_SKIP),
                   train_classes=Counter(rows[i]["cat"] for i in TRAIN),manifest=manifest)
    (OUT/"preparation.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print("READY",counts,flush=True)


def train():
    from ultralytics import YOLO
    if RUN.exists():
        raise FileExistsError(RUN)
    assert sha(PT)==SHA and (OUT/"preparation.json").exists()
    model = YOLO(str(PT))
    assert model.names=={0:"lighter"}
    model.train(data=str(OUT/"data.yaml"), epochs=EPOCHS, patience=0, imgsz=640, batch=16,
                device=0, workers=4, project=str(RUNS), name=RUN.name, exist_ok=False,
                optimizer="AdamW", lr0=.0001, cos_lr=True, warmup_epochs=2, warmup_bias_lr=.001,
                mosaic=.25, close_mosaic=6, seed=42, freeze=None, save_period=5, plots=True)
    shutil.copyfile(OUT/"preparation.json", RUN/"data_preparation.json")
    assert sha(PT)==SHA


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["prepare","train","both"])
    action=parser.parse_args().action
    if action in ("prepare","both"):
        prepare()
    if action in ("train","both"):
        train()
