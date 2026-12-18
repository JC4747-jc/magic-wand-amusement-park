"""Offline v9 sensitivity to a second JPEG generation, not a PICO encoder benchmark."""
import csv
import math
import os
import sys
import time
from pathlib import Path
import cv2
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
os.environ['YOLO_OFFLINE'] = 'true'
sys.path.insert(0, str(root/'object-detection-demo'))
from detector_config import load_detector, ACTIVE_VERSION, WEIGHTS_PATH

assert ACTIVE_VERSION == 'v9'
model = load_detector(WEIGHTS_PATH, conf=.28, imgsz=640, iou=.7)
assert model.magicmr_detector_identity['sha256'] == '6f0b12ef5a36d3d00b46659392b444e3f858579d7c15e1b4c2ff09190444b906'


def ratio(image, box):
    x, y, x2, y2 = map(round, box[:4])
    if x2 <= x or y2 <= y:
        return 0
    b, g, r = cv2.split(image[y:y2,x:x2].astype(np.int16))
    return round(float(((b >= 65) & (b-r >= 36) & (b-g >= 25) & (g < 130) & (r < 125)).mean()), 5)


def measure(version, folder):
    files = sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
    start = int(files[0].stem.split('_')[2])
    frames = {}
    with (here.parent/'follow-112-20261216'/f'boxes{version}.csv').open() as f:
        for r in csv.DictReader(f):
            if r['model'] != 'v9':
                continue
            key = int(r['frame']), int(r['ms'])
            boxes = frames.setdefault(key, [])
            if int(r['index']) >= 0:
                boxes.append(tuple(float(r[k]) for k in ['x1','y1','x2','y2','confidence','blue']))
    samples = {q: [] for q in (0, 90, 85, 80, 75)}
    for (index, ms), baseline in frames.items():
        path = files[index-1]
        assert tuple(map(int,path.stem.split('_'))) == (index,index,start+ms)
        data = np.frombuffer(path.read_bytes(), np.uint8)
        image = cv2.imdecode(data,1)
        assert image.shape == (480,640,3)
        for quality, rows in samples.items():
            if quality:
                t = time.perf_counter()
                ok, encoded = cv2.imencode('.jpg',image,[cv2.IMWRITE_JPEG_QUALITY, quality])
                elapsed = (time.perf_counter()-t)*1000
                assert ok
                frame = cv2.imdecode(encoded,1)
                det = model.predict(frame,device=0,imgsz=640,conf=.28,iou=.7,max_det=5,
                                    verbose=False,show=False,save=False)[0].boxes.data.cpu().tolist()
                boxes = [(*b[:5],ratio(image,b)) for b in det if int(b[5]) == 0]
            else:
                boxes, encoded, elapsed = baseline, data, 0
            blue = [b for b in boxes if b[5] >= .18]
            valid = [b for b in blue if b[0]>4 and b[1]>4 and b[2]<636 and b[3]<476 and b[3]-b[1]>=20]
            rows.append((ms, len(encoded), elapsed, bool(blue), bool(boxes and boxes[0][5]>=.18),
                         any(b[2]-b[0]>=20 for b in valid), any((b[2]-b[0])*.3>=7 for b in valid)))
        if len(samples[0])%400 == 0:
            print(version, len(samples[0]), flush=True)
    for q, rows in samples.items():
        times = [r[0] for r in rows if r[3]]
        gaps = sorted(b-a for a,b in zip(times,times[1:]))
        yield [version,q,len(rows),round(np.mean([r[1] for r in rows])),round(np.median([r[2] for r in rows]),3),
               len(times),sum(r[4] for r in rows),sum(r[5] for r in rows),sum(r[6] for r in rows),
               gaps[math.ceil(.95*len(gaps))-1],sum(g>400 for g in gaps)]


with (here/'quality.csv').open('w', newline='') as f:
    out = csv.writer(f)
    out.writerow('clip,reencode,frames,mean_bytes,opencv_median_ms,blue,top_blue,width20,old_width,p95_ms,gaps400'.split(','))
    for pair in [('110','ab110-20261214-224706'),('109','ab109-20261214-222206')]:
        for result in measure(*pair):
            print(result,flush=True)
            out.writerow(result)
        f.flush()
