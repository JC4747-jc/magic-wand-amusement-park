"""Replay archived v9 candidate gaps, then run controlled stereo tests."""
import csv
import math
import sys
import tempfile
from pathlib import Path
import cv2
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import compile_and_run, table, read, src, root

stereo = src/'Stereo'
tracker = [stereo/'ShortVisualTrack.cs',stereo/'LighterAppearanceTrack.cs']
tmp = bench.scratch = root/'.codex-tmp'/here.name
tmp.mkdir(parents=True,exist_ok=True)
caps = (0,5,8,12)

def center(b):
    return (b[0]+b[2])/2,(b[1]+b[3])/2

def distant(a,b):
    return math.dist(center(a),center(b))>180 and (
        min(a[2],b[2])<=max(a[0],b[0]) or min(a[3],b[3])<=max(a[1],b[1]))

def viable(b):
    x,y,X,Y,conf,blue=b
    return x>4 and y>4 and X<636 and Y<476 and X-x>=20 and Y-y>=24 and blue>=.18

def archived(v,folder,patches):
    images = sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
    start = int(images[0].stem.split('_')[2])
    frames = {}
    for r in read(here.parent/'follow-112-20261216'/f'boxes{v}.csv'):
        if r['model']!='v9': continue
        boxes=frames.setdefault((int(r['frame']),int(r['ms'])),[])
        if r['index']!='-1':
            boxes.append(tuple(float(r[k]) for k in ('x1','y1','x2','y2','confidence','blue')))
    ids,t=zip(*frames)
    boxes=list(frames.values())
    assert len(ids)==(1654 if v==110 else 1266) and all(b>a for a,b in zip(t,t[1:]))
    seeds={i:next(b for b in group if viable(b)) for i,group in enumerate(boxes) if any(map(viable,group))}
    keys=list(seeds)
    tasks=[]
    for n,i in enumerate(keys):
        ref=seeds[i]
        velocity=(0,0)
        if n:
            prev=keys[n-1]
            dt=t[i]-t[prev]
            if 20<=dt<=200:
                velocity=tuple(1000*(x-y)/dt for x,y in zip(center(ref),center(seeds[prev])))
        for j in range(i+1,len(ids)):
            if j in seeds or t[j]-t[i]>400: break
            if all(distant(ref,b) for b in boxes[j]):
                tasks.append([i,j,t[j]-t[i],*ref[:4],*velocity])
    # Pick six evenly spaced high-confidence, blue-rich templates from each recording.
    pool=[i for i,b in seeds.items() if b[4]>=.5 and b[5]>=.4 and b[2]-b[0]>=26]
    assert len(pool)>=6
    chosen={pool[int(k)] for k in np.linspace(0,len(pool)-1,6)}
    def image(i):
        path=images[ids[i]-1]
        assert tuple(map(int,path.stem.split('_')))==(ids[i],ids[i],start+t[i])
        a=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),1)
        assert a.shape==(480,640,3)
        return a
    with tempfile.TemporaryDirectory(dir=tmp) as temp:
        gray=Path(temp)/'gray.bin'
        with gray.open('wb') as out:
            for j in range(len(ids)):
                a=cv2.cvtColor(image(j),cv2.COLOR_BGR2GRAY)
                out.write(a.tobytes())
                if j in chosen:
                    x,y,X,Y=map(round,seeds[j][:4])
                    patches.append(dict(recording=v,frame=ids[j],texture=len(patches)))
                    with (tmp/'patches.bin').open('ab') as f:
                        f.write(cv2.resize(a[y:Y,x:X],(32,80)).tobytes())
        with (tmp/'tasks.csv').open('w',newline='') as f:
            csv.writer(f).writerows(tasks)
        compile_and_run('Left',tracker+[here/'Left.cs'],gray,'tasks.csv','hits.csv')
    details=[]
    seen=set()
    for r in read(tmp/'hits.csv'):
        i,j=int(r['seed']),int(r['frame'])
        cap=int(r['cap'])
        assert (cap,j) not in seen and int(r['ms'])<=400 and int(r['attempt'])<=cap
        seen.add((cap,j))
        blue=''
        if int(r['found']):
            x,y,w,h=[float(r[k]) for k in ('x','y','w','h')]
            b,g,red=cv2.split(image(j)[round(y):round(y+h),round(x):round(x+w)].astype(np.int16))
            blue=round(float(((b>=65)&(b-red>=36)&(b-g>=25)&(g<130)&(red<125)).mean()),6)
        details.append(dict(recording=v,seedId=ids[i],frameId=ids[j],blue=blue,**r))
    totals=[]
    previous=set()
    for cap in caps:
        rows=[r for r in details if int(r['cap'])==cap]
        hits={int(r['frame']) for r in rows if int(r['found'])}
        assert previous<=hits
        previous=hits
        good={int(r['frame']) for r in rows if r['blue']!='' and r['blue']>=.18}
        timestamps=sorted(t[j] for j in set(keys)|good)
        gaps=sorted(b-a for a,b in zip(timestamps,timestamps[1:]))
        totals.append(dict(recording=v,cap=cap,frames=len(ids),seeds=len(keys),searches=len(rows),
                           matches=len(hits),blue_matches=len(good),below_cut=len(hits-good),
                           proxy_gap95_ms=gaps[math.ceil(.95*len(gaps))-1],proxy_max_gap_ms=max(gaps)))
        print(totals[-1],flush=True)
    return totals,details

def left():
    (tmp/'patches.bin').write_bytes(b'')
    totals,events,patches=[],[],[]
    for v,folder in [(110,'ab110-20261214-224706'),(109,'ab109-20261214-222206')]:
        score,rows=archived(v,folder,patches)
        totals.extend(score)
        events.extend(rows)
    table(here/'left-summary.csv',totals)
    table(here/'left-events.csv',events)
    table(here/'textures.csv',patches)

if __name__=='__main__':
    if '--stereo-only' not in sys.argv:
        left()
    if '--left-only' not in sys.argv:
        from score import stereo_test
        stereo_test(here,tmp,tracker,stereo,src,bench)
