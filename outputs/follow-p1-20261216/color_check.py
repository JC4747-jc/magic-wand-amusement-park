"""Offline proxy only for the blue handheld object in the two recordings."""
from bench import capture,interval,read,path,table
import cv2
import numpy as np

files=sorted(capture.glob('*.jpg'))
rows=read(path('candidates'))
assert len(files)==len(rows)
out=[]
for f,r in zip(files,rows):
    i=int(r['frame'])
    assert int(f.stem.split('_')[1])==i
    if not interval[0]<=int(r['send_ms'])<=interval[1] or not int(r['count']): continue
    im=cv2.imdecode(np.frombuffer(f.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
    for j in range(int(r['count'])):
        x,y,X,Y=[round(float(r[f'{k}_{j}'])) for k in ('x1','y1','x2','y2')]
        b,g,a=cv2.split(im[y:Y,x:X].astype(np.int16))
        # Distinguish the handheld royal blue lighter from the light blue tube at the desk.
        blue=(b>=65)&(b-a>=36)&(b-g>=25)&(g<130)&(a<125)
        out.append(dict(frame=i,index=j,x=x,y=y,width=X-x,height=Y-y,blue_ratio=round(float(blue.mean()),5)))
table(path('blue'),out)
