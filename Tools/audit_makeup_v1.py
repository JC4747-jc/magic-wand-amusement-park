"""Screen the Roboflow makeup v1 ZIP with the frozen V9 detector, without extracting it."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Find lighter"
ZIP = DATA / "makeup.v1i.yolo26.zip"
OLD = DATA / "detect_merged_v9_modern"
OUT = DATA / "audit_makeup_v1"
PT = ROOT / "object-detection-demo/weights/best_yolo26n_modern_v9_35e.pt"
SHA = "6f0b12ef5a36d3d00b46659392b444e3f858579d7c15e1b4c2ff09190444b906"
SPLITS = ("train", "valid", "test")
THRESHOLDS = (.28, .399, .50)


def save(file, data):
    (OUT/file).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def read_img(z, name):
    arr = np.frombuffer(z.read(name), dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None or img.shape != (640,640,3):
        raise ValueError(name)
    return img


def phashes(img):
    small = cv2.resize(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(32,32),interpolation=cv2.INTER_AREA)
    # Eight right-angle and mirrored views for near-duplicate screening.
    views = [np.rot90(v,i) for v in (small,small[:,::-1]) for i in range(4)]
    result = []
    for v in views:
        coeff = cv2.dct(v.astype(np.float32))[:8,:8]
        result.append(np.packbits(coeff > np.median(coeff)).tobytes().hex())
    return result


def parse_label(raw, classes):
    boxes = []
    for line in raw.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        cls,x,y,w,h = map(float,line.split())
        if not (cls.is_integer() and 0<=cls<len(classes) and 0<=x<=1 and 0<=y<=1 and 0<w<=1 and 0<h<=1):
            raise ValueError(line)
        boxes.append([classes[int(cls)],x,y,w,h])
    return boxes


def scan():
    from benchmark_pico_yolo import server
    cfg = server.InferenceConfig("0", False, 640, .05, .7, 5)
    OUT.mkdir(exist_ok=True)
    if (OUT/"scan.json").exists():
        raise FileExistsError(OUT/"scan.json")
    assert hashlib.sha256(PT.read_bytes()).hexdigest()==SHA
    with ZIP.open("rb") as f:
        archive_hash = hashlib.file_digest(f,"sha256").hexdigest()
    model = server.load_detector(PT, conf=cfg.conf, imgsz=640, iou=.7)
    server.warmup_model(model, cfg, "0")
    assert model.predictor.device.type == "cuda" and not model.predictor.model.fp16
    records = []
    with ZipFile(ZIP) as z:
        assert z.testzip() is None
        members = Counter(z.namelist())
        repeated = {name:n for name,n in members.items() if n>1}
        assert set(repeated) <= {"data.yaml"}
        configs = [z.read(m) for m in z.infolist() if m.filename=="data.yaml"]
        classes = yaml.safe_load(configs[-1])["names"]
        print("YAML copies",len(configs),"distinct",len(set(configs)),"classes",classes)
        for doc in ("README.dataset.txt","README.roboflow.txt","data.yaml"):
            (OUT/("source_"+doc)).write_bytes(z.read(doc))
        images = sorted((n for n in members if n.endswith(".jpg")),key=lambda n:(SPLITS.index(n.split("/")[0]),n))
        assert len(images) == 5006
        assert {n.replace("/images/","/labels/")[:-4]+".txt" for n in images} == {n for n in members if "/labels/" in n}
        for i,name in enumerate(images):
            split,kind,filename = name.split("/")
            assert split in SPLITS and kind=="images"
            img = read_img(z,name)
            label = name.replace("/images/","/labels/")[:-4]+".txt"
            try:
                boxes = parse_label(z.read(label),classes)
                problem = ""
            except ValueError as ex:
                problem = str(ex)
                boxes = []
            preds = server.run_yolo_predict(model,img,"0",cfg)[0].boxes.data.cpu().tolist()
            records.append(dict(id=i, path=name, group=filename.split(".rf.")[0], split=split,
                original=boxes, problem=problem, sha256=hashlib.sha256(img).hexdigest(),
                phash=phashes(img), boxes=preds, score=max((b[4] for b in preds),default=0)))
            if (i+1)%500==0 or i+1==len(images):
                print(i+1, "candidate images", [sum(r["score"]>=t for r in records) for t in THRESHOLDS], flush=True)
    summary = {"zip_sha256":archive_hash,"v9_sha256":SHA,"config":vars(cfg),
               "yaml_files":len(configs),"distinct_yaml":len(set(configs)),
               "invalid_source_labels":sum(bool(r["problem"]) for r in records),
               "empty_source_labels":sum(not r["original"] for r in records),
               "distinct_pixels":len({r["sha256"] for r in records}),"groups":len({r["group"] for r in records})}
    print(summary)
    save("scan.json",dict(summary=summary,images=records))


if __name__=="__main__":
    scan()
