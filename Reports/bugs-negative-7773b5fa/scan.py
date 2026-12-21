import hashlib,json,sys
from pathlib import Path
import cv2,torch
from ultralytics import YOLO
torch.set_num_threads(1)
cv2.setNumThreads(1)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
root=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4')
m=json.loads(Path('Reports/six-ready-20261219/manifest.json').read_bytes())
weight=Path('object-detection-demo/yolov8n.pt')
assert sha(weight)=='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
model=YOLO(str(weight))
idx=next(i for i,n in model.names.items() if n=='clock')
rows={}
for x in m['records']:
 if x['side']!='train' or not x['path'].startswith('room/train/images/'):continue
 p=root/x['path']
 assert sha(p)==m['files'][x['path']]
 result=model.predict(source=str(p),imgsz=640,classes=[idx],conf=.05,device='cpu',verbose=False)[0]
 rows[x['path']]=result.boxes.data.tolist()
assert len(rows)==83
(Path(sys.argv[1])/'candidates.json').write_bytes(json.dumps(rows).encode())
