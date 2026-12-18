"""Rebuild v9 outputs and validate the archived v6 cache on matching frames. No preview."""
from pathlib import Path
import os,sys,hashlib,csv
here=Path(__file__).resolve().parent
root=here.parents[1]
scratch=root/'.codex-tmp'/here.name
scratch.mkdir(exist_ok=True)
old=here.parent/'follow-p1-20261216'
os.environ['YOLO_OFFLINE']='true'
sys.path.insert(0,str(root/'object-detection-demo'))
import cv2
import numpy as np
from detector_config import load_detector,CHECKPOINTS
def infer(model,frame):
    results=model.predict(frame, device=0, imgsz=640, conf=.28, iou=.7, max_det=5,verbose=False,save=False,show=False)[0]
    return [row[:5] for row in results.boxes.data.cpu().tolist() if int(row[5])==0]
def detector(key,digest):
    w=root/'object-detection-demo/weights'/CHECKPOINTS[key]
    assert hashlib.sha256(w.read_bytes()).hexdigest()==digest
    return load_detector(w,conf=.28,imgsz=640,iou=.7)
v6=detector('v6','999bca4f5bf96aeed3ac0f1047e31530e4eb4584873c85dd5bd00031fc71fb3a')
v9=detector('v9','6f0b12ef5a36d3d00b46659392b444e3f858579d7c15e1b4c2ff09190444b906')
for version,folder,suffix,lo,hi in [('110','ab110-20261214-224706','',5475,44469),('109','ab109-20261214-222206','109',12394,54577)]:
    files=sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
    with (old/('candidates'+suffix+'.csv')).open() as f: base=list(csv.reader(f))[1:]
    assert len(files)==len(base)>1700
    checks=0
    with (here/f'boxes{version}.csv').open('w',newline='') as f, (scratch/f'gray{version}.bin').open('wb') as g:
        writer=csv.writer(f)
        writer.writerow('frame,ms,model,index,x1,y1,x2,y2,confidence,blue'.split(','))
        for n,(file,r) in enumerate(zip(files,base),1):
            seq,i,stamp=map(int,file.stem.split('_'))
            if n==1: start=stamp
            assert seq==i==n==int(r[0]) and int(r[1])==stamp-start
            ms=stamp-start
            frame=cv2.imdecode(np.frombuffer(file.read_bytes(),dtype=np.uint8),1)
            assert frame.shape==(480,640,3)
            boxes6=np.array([float(v) for v in r[3:3+5*int(r[2])]]).reshape(-1,5)
            if i%41==0 or i in (248,1354,1194):
                check=np.array(infer(v6,frame)).reshape(-1,5)
                assert check.shape==boxes6.shape and np.allclose(check,boxes6,atol=.002), (i,check,boxes6)
                checks+=1
            boxes9=infer(v9,frame)
            if not lo<=ms<=hi: continue
            g.write(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY).tobytes())
            for model,boxes in [('v6',boxes6),('v9',boxes9)]:
                if not len(boxes): writer.writerow([i,ms,model,-1]+['']*6)
                for j,box in enumerate(boxes):
                    x,y,X,Y=map(round,box[:4])
                    b,gc,a=cv2.split(frame[y:Y,x:X].astype(np.int16))
                    blue=(b>=65)&(b-a>=36)&(b-gc>=25)&(gc<130)&(a<125)
                    writer.writerow([i,ms,model,j,*box,round(float(blue.mean()),5)])
    print(version,len(files),'v6 cache spot checks',checks,flush=True)
