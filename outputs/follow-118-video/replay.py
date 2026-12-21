"""Replay two PICO JPEG streams at recorded timestamps. No synthesized right eye."""
from pathlib import Path
from collections import defaultdict
import csv, math, sys, subprocess, tempfile, statistics
import cv2
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import root,src,read,table,replace_once
tmp=bench.scratch=root/'.codex-tmp'/here.name
tmp.mkdir(exist_ok=True)
stereo=src/'Stereo'
tracker=stereo/'ShortVisualTrack.cs'
legacy=subprocess.check_output(['git','show','8e6c1cf:Assets/Scripts/Perception/Stereo/ShortVisualTrack.cs'],cwd=root).decode('utf-8-sig')
(tmp/'Old.cs').write_text(legacy.replace('ShortVisualTrack','OldTrack'),encoding='utf8')
# Offline counterfactual. One genuine failed match, then return very close
# to the last accepted local point. Repeated jump rejections never qualify.
trial=tracker.read_text(encoding='utf-8-sig').replace('ShortVisualTrack','TrialTrack')
for a,b in [
    ('bool hasCandidate;', 'bool hasCandidate, lostTemplate;'),
    ('hasCandidate = JumpRejected = false;', 'hasCandidate = JumpRejected = lostTemplate = false;'),
    ('float elapsed = time - confirmedAt;', '''float elapsed = time - confirmedAt;
            if(lostTemplate && confirmedAt>seedTime && elapsed<=.10f &&
               Vector2.Distance(origin,box.center)<=.30f*reference.width) return true;'''),
    ('lastSearch = time;\n            attempts++;', 'lostTemplate = !matched;\n            lastSearch = time;\n            attempts++;')
]:
    trial=replace_once(trial,a,b)
(tmp/'Trial.cs').write_text(trial,encoding='utf8')

def viable(b):
    x,y,X,Y,score,blue=b
    return min(x,y,640-X,480-Y)>4 and X-x>=20 and Y-y>=24 and blue>=.18
def center(b): return ((b[0]+b[2])*.5,(b[1]+b[3])*.5)
def distant(a,b):
    return math.dist(center(a),center(b))>180 and (min(a[2],b[2])<=max(a[0],b[0]) or min(a[3],b[3])<=max(a[1],b[1]))
def iou(a,b):
    x,y,X,Y=a[:4]
    area=max(0,min(X,b[2])-max(x,b[0]))*max(0,min(Y,b[3])-max(y,b[1]))
    return area/((X-x)*(Y-y)+(b[2]-b[0])*(b[3]-b[1])-area)
def p95(v): return sorted(v)[math.ceil(.95*len(v))-1] if v else ''
def old_box(r):
    x,y,w,h=[float(r[k]) for k in ('x','y','w','h')]
    return x,y,x+w,y+h
def load_data(v,folder):
    images=sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
    start=int(images[0].stem.split('_')[2])
    frames={}
    times={}
    for r in read(here.parent/'follow-112-20261216'/f'boxes{v}.csv'):
        if r['model']!='v9':continue
        i=int(r['frame'])
        times[i]=int(r['ms'])
        frames.setdefault(i,[])
        if r['index']!='-1': frames[i].append(tuple(float(r[k]) for k in ('x1','y1','x2','y2','confidence','blue')))
    assert len(frames)==(1654 if v==110 else 1266)
    assert list(frames)==list(range(min(frames),max(frames)+1))
    seeds={i:next(b for b in boxes if viable(b)) for i,boxes in frames.items() if any(map(viable,boxes))}
    jobs=[]
    last=None
    count=0
    for i,a in seeds.items():
        velocity=0,0
        if last and 20<=times[i]-times[last]<=200:
            velocity=tuple(1000*(x-y)/(times[i]-times[last]) for x,y in zip(center(a),center(seeds[last])))
        last=i
        def task(test,j):
            jobs.append([test,i,j,times[j]-times[i],*a[:4],*velocity])
        for j in range(i+1,max(frames)+1):
            if j in seeds or times[j]-times[i]>400: break
            if all(distant(a,b) for b in frames[j]):task('natural',j)
        # Non-overlapping dropout windows. Feed only the first detection.
        # Held-out high-confidence boxes are read for scoring after tracking.
        if a[4]>=.5 and a[5]>=.25 and i>count:
            count=i+10
            for j in range(i+1,min(count,max(frames))+1):
                if times[j]-times[i]>400:break
                task('masked',j)
    with (tmp/'jobs.csv').open('w',newline='') as f:
        csv.writer(f).writerows(jobs)
    with tempfile.TemporaryDirectory(dir=tmp) as work:
        path=Path(work)/'stream.gray'
        with path.open('wb') as gray:
            for i,im in enumerate(images,1):
                seq,fid,stamp=map(int,im.stem.split('_'))
                assert seq==fid==i
                if i in times:assert stamp-start==times[i]
                a=cv2.imread(str(im))
                assert a.shape==(480,640,3)
                gray.write(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).tobytes())
        bench.compile_and_run('VideoReplay',[stereo/'LighterAppearanceTrack.cs',tracker,tmp/'Old.cs',tmp/'Trial.cs',here/'VideoReplay.cs'],path,tmp/'jobs.csv',tmp/'output.csv')
    rows=read(tmp/'output.csv')
    assert len(rows)==len(jobs)*3
    expected={(int(r['seedId']),int(r['frameId'])):r for r in read(here.parent/'follow-b1-20261218/left-events.csv') if r['cap']=='12' and int(r['recording'])==v}
    for r in rows:
        seed,i=int(r['seed']),int(r['frame'])
        r.update(video=v,time_ms=times[i],iou='',error_px='',pass50='',reference=0)
        if r['test']=='natural' and r['version']=='117' and r['result']!='inactive':
            original=expected.pop((seed,i))
            assert (r['result']=='hit')==bool(int(original['found']))
            if r['result']=='hit':assert math.dist(center(old_box(r)),center(old_box(original)))<.002
        if r['test']=='masked' and i in seeds and seeds[i][4]>=.5 and seeds[i][5]>=.25:
            r.update(reference=1,pass50=0)
            if r['result']=='hit':
                b=old_box(r)
                ov=iou(b,seeds[i])
                r.update(error_px=round(math.dist(center(b),center(seeds[i])),3),iou=round(ov,4),pass50=int(ov>=.5))
    assert not expected
    for mode in ['117','118','trial']:
        actual=[r for r in rows if r['test']=='natural' and r['version']==mode]
        hits=[int(r['frame']) for r in actual if r['result']=='hit']
        ts=sorted(times[i] for i in set(seeds)|set(hits))
        gaps=[b-a for a,b in zip(ts,ts[1:])]
        natural.append(dict(video=v,video_frames=len(images),active=len(times),mode=mode,seeds=len(seeds),
            searched=sum(r['result']!='inactive' for r in actual),jumps=sum(r['result']=='jump' for r in actual),
            hits=len(hits),total=len(ts),p95_ms=p95(gaps),max_ms=max(gaps),over100=sum(x>100 for x in gaps),over400=sum(x>400 for x in gaps)))
        masked=[r for r in rows if r['test']=='masked' and r['version']==mode]
        for label,lo,hi in [('all',1,10),('1-3',1,3),('4-6',4,6),('7-10',7,10)]:
            visible=[r for r in masked if lo<=int(r['step'])<=hi and r['reference']]
            errors=[r['error_px'] for r in visible if r['result']=='hit']
            passed=sum(r['pass50'] for r in visible)
            hidden.append(dict(video=v,mode=mode,step=label,windows=len({r['seed'] for r in visible}),references=len(visible),
                hits=len(errors),pass50=passed,miss=len(visible)-len(errors),below50=len(errors)-passed,
                median_px=statistics.median(errors) if errors else '',p95_px=p95(errors)))
    if v==109:
        table(here/'turn.csv',[r for r in rows if r['test']=='natural' and r['seed']=='795'])
    print(natural[-3:],flush=True)
    print([r for r in hidden if r['video']==v and r['step']=='all'],flush=True)
    return rows

natural=[];hidden=[];all_rows=[]
for version,folder in [(110,'ab110-20261214-224706'),(109,'ab109-20261214-222206')]:
    all_rows.extend(load_data(version,folder))
table(here/'natural.csv',natural)
table(here/'masked.csv',hidden)
table(here/'events.csv',all_rows)
