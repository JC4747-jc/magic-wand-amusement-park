"""Optional offline rebuild of the candidate list, using the unmodified v6 model."""
import csv
import hashlib
import os
import sys
from bench import root, capture, validation, path

os.environ['YOLO_OFFLINE'] = 'true'
sys.path.insert(0, str(root / 'object-detection-demo'))
import cv2
import numpy as np
from detector_config import load_detector, WEIGHTS_PATH

files = sorted(capture.glob('*.jpg'))
assert len(files)==(1749 if validation else 1969)
assert hashlib.sha256(WEIGHTS_PATH.read_bytes()).hexdigest() == '999bca4f5bf96aeed3ac0f1047e31530e4eb4584873c85dd5bd00031fc71fb3a'
model = load_detector(WEIGHTS_PATH, conf=.28, imgsz=640, iou=.7)
out = []
for index, file in enumerate(files, 1):
    seq, fid, stamp = map(int, file.stem.split('_'))
    assert seq == fid == index
    if index == 1:
        start = stamp
    frame = cv2.imdecode(np.frombuffer(file.read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    assert frame.shape == (480,640,3)
    result = model.predict(frame, device=0, imgsz=640, conf=.28, iou=.7, max_det=5,
                           verbose=False, save=False, show=False)[0]
    boxes = result.boxes.data.cpu().tolist()
    row = [fid, stamp-start, len(boxes)]
    for x1,y1,x2,y2,conf,cls in boxes:
        assert int(cls)==0
        row.extend((x1,y1,x2,y2,conf))
    out.append(row)
with path('candidates').open('w',newline='') as handle:
    writer = csv.writer(handle)
    writer.writerow(['frame','send_ms','count']+
                    [f'{col}_{i}' for i in range(5) for col in ('x1','y1','x2','y2','confidence')])
    writer.writerows(r+['']*(28-len(r)) for r in out)
print('v6 cache:',len(out),'frames;',sum(r[2]>0 for r in out),'with detections')
