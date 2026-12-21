"""Extract one fixed v9 ROI per archived stereo pair for all B3 policies."""
import csv, json, os, sys
from pathlib import Path
import cv2
import numpy as np

here=Path(__file__).resolve().parent
root=here.parents[1]
os.environ['YOLO_OFFLINE']='true'
os.environ['YOLO_CONFIG_DIR']=str(root/'.codex-tmp'/here.name/'yolo')
sys.path.insert(0,str(root/'object-detection-demo'))
from detector_config import load_detector, WEIGHTS_PATH, ACTIVE_VERSION
assert ACTIVE_VERSION=='v9'
model=load_detector(WEIGHTS_PATH,conf=.28,imgsz=640,iou=.7)
assert model.magicmr_detector_identity['sha256']=='6f0b12ef5a36d3d00b46659392b444e3f858579d7c15e1b4c2ff09190444b906'
paths=sorted((root/'.codex-tmp').glob('*-captures/*/*/right.png'))
rows=[]
for p in paths:
    meta=json.loads((p.parent/'header.json').read_text())
    image=cv2.flip(cv2.imread(str(p.parent/'left.png')),0)
    assert image.shape==(480,640,3)
    ok,jpg=cv2.imencode('.jpg',image,[cv2.IMWRITE_JPEG_QUALITY,90])
    assert ok
    boxes=model.predict(cv2.imdecode(jpg,1),imgsz=640,conf=.28,iou=.7,max_det=5,verbose=False)[0].boxes.data.cpu().tolist()
    boxes=[b for b in boxes if int(b[5])==0]
    box=max(boxes,key=lambda b:b[4])[:5] if boxes else ['']*5
    rows.append([p.parent.relative_to(root/'.codex-tmp').as_posix(),meta['frame_id'],meta['timestamp_ns'],len(boxes),*box])
with (here/'detections.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('directory frame stamp boxes x1 y1 x2 y2 score'.split())
    writer.writerows(rows)
print('pairs',len(rows),'detected',sum(bool(r[3]) for r in rows))
