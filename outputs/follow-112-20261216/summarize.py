"""Evaluate local responses on frames hidden from the tracker and on actual v9 misses."""
import cv2
import numpy as np
from local import prepare,root,here,temp,read,table,overlap
results=[]
for v,folder in [('110','ab110-20261214-224706'),('109','ab109-20261214-222206')]:
    _,ids,boxes=prepare(v)
    files=sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
    def references(j):
        return [b for m in boxes.values() for b in m[j] if b[5]>=.18]
    marked={}
    def ratio(j,box):
        if j not in marked:
            im=cv2.imdecode(np.frombuffer(files[ids[j]-1].read_bytes(),dtype=np.uint8),1)
            b,g,r=cv2.split(im.astype(np.int16))
            marked[j]=(b>=65)&(b-r>=36)&(b-g>=25)&(g<130)&(r<125)
        x,y,X,Y=map(round,box)
        return float(marked[j][y:Y,x:X].mean())
    details=[]
    for radius in (36,48,60):
        inputs=read(temp/f'track{v}r{radius}.csv')
        for d in inputs:
            j=int(d['frame'])
            ref=references(j)
            found=d['found']=='1'
            if found:
                x,y,w,h=(float(d[k]) for k in ['x','y','width','height'])
                box=(x,y,x+w,y+h)
                blue=ratio(j,box)
                iou=max([overlap(box,b) for b in ref]+[0])
            else: blue=iou=0
            d.update(radius=radius,hasLabel=int(bool(ref)),same=int(iou>.45),blue=round(blue,4),proxy=int(blue>=.18),
                     frameId=ids[j],seedId=ids[int(d['seed'])],rawEmpty=int(not boxes['v9'][j]))
            details.append(d)
        for profile in ('masked','empty','outside'):
            for ttl in (400,500,600,800):
                for limit in (5,8,12,16):
                    group=[d for d in inputs if d['profile']==profile and int(d['ms'])<=ttl and int(d['rank'])<=limit]
                    matched=[d for d in group if d['found']=='1']
                    results.append(dict(recording=v,radius=radius,profile=profile,ttl=ttl,attempts=limit,
                        searched=sum(int(d['ready']) for d in group),found=len(matched),
                        labeled=sum(d['hasLabel'] for d in group),agree=sum(d['same'] for d in matched),
                        disagree=sum(d['hasLabel']-d['same'] for d in matched),
                        blue=sum(d['proxy'] for d in matched),other=len(matched)-sum(d['proxy'] for d in matched),
                        nonempty=sum(1-d['rawEmpty'] for d in matched)))
    table(here/f'local-details{v}.csv',[d for d in details if d['profile']!='masked' and d['found']=='1'])
table(here/'local.csv',results)
for r in results:
    if (r['ttl'],r['attempts']) in [(400,5),(400,8),(400,12),(400,16),(500,16),(600,16),(800,16)] and (r['radius']==36 or r['attempts']==5):
        print(*r.values())
