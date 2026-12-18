"""Offline left-eye test. Colour labels are an evaluation proxy, never provided to the search."""
import sys,csv,math,statistics as st
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import root,src,read,table,compile_and_run,replace_once
temp=bench.scratch=root/'.codex-tmp'/here.name
temp.mkdir(exist_ok=True)
stereo=src/'Stereo'
def center(b):return (b[0]+b[2])/2,(b[1]+b[3])/2
def viable(b):
    x,y,X,Y=b[:4]
    return x>4 and y>4 and X<636 and Y<476 and X-x>=24 and Y-y>=20
def overlap(a,b):
    w=max(0,min(a[2],b[2])-max(a[0],b[0]))
    h=max(0,min(a[3],b[3])-max(a[1],b[1]))
    return w*h/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-w*h)
def prepare(v):
    stamps={}
    for r in read(here/f'boxes{v}.csv'):stamps[int(r['frame'])]=int(r['ms'])
    ids=list(stamps)
    boxes={m:[[] for i in ids] for m in ('v6','v9')}
    for r in read(here/f'boxes{v}.csv'):
        if r['index']=='-1':continue
        k=int(r['frame'])-ids[0]
        assert ids[k]==int(r['frame'])
        boxes[r['model']][k].append(tuple(float(r[key]) for key in ['x1','y1','x2','y2','confidence','blue']))
    t=list(stamps.values())
    records=[]
    for m,frames in boxes.items():
        for cut in (.15,.18,.22):
            valid=[[b for b in a if b[5]>=cut] for a in frames]
            keys=[j for j,a in enumerate(valid) if a]
            gaps=[t[i]-t[j] for j,i in zip(keys,keys[1:])]
            records.append(dict(recording=v,model=m,cut=cut,frames=len(ids),anyBox=sum(bool(a) for a in frames),
                proxy=len(keys),top1=sum(bool(a) and a[0][5]>=cut for a in frames),
                strong=sum(any(b[4]>=.5 for b in a) for a in valid),
                twins=sum(any(overlap(a,b)>=.92 for k,a in enumerate(f) for b in f[:k]) for f in valid),
                gap95_ms=sorted(gaps)[math.ceil(.95*len(gaps))-1],longest_ms=max(gaps),over400=sum(dt>400 for dt in gaps)))
    target=[[b for b in frames if b[5]>=.18] for frames in boxes['v9']]
    seeds={i:next(b for b in a if viable(b)) for i,a in enumerate(target) if any(viable(b) for b in a)}
    keys=list(seeds)
    def add(kind,i,j,n,vel):
        rows.append([kind,i,j,t[j]-t[i],n,*seeds[i][:4],*vel])
    rows=[]
    for mode in ('empty','outside','masked'):
        for rank,i in enumerate(keys):
            b=seeds[i]
            if mode=='masked' and rank%6:continue
            vel=(0,0)
            if rank:
                prev=keys[rank-1]
                dt=t[i]-t[prev]
                if 20<=dt<=200:
                    vel=tuple(1000*(x-y)/dt for x,y in zip(center(b),center(seeds[prev])))
            attempts=0
            for j in range(i+1,len(ids)):
                if t[j]-t[i]>800:break
                if mode=='masked':
                    attempts+=1
                    if attempts>16:break
                    add(mode,i,j,attempts,vel)
                    continue
                if j in seeds:break
                candidates=boxes['v9'][j]
                if candidates and mode=='empty':continue
                if candidates and not all(math.dist(center(c),center(b))>180 and overlap(b,c)==0 for c in candidates):continue
                attempts+=1
                if attempts>16:break
                add(mode,i,j,attempts,vel)
    with (temp/f'local{v}.csv').open('w',newline='') as f:csv.writer(f).writerows(rows)
    return records,ids,boxes
if __name__=='__main__':
    pairs={v:prepare(v) for v in ['110','109']}
    table(here/'coverage.csv',[r for data,_,_ in pairs.values() for r in data])
    for r in read(here/'coverage.csv'):
        if r['cut']=='0.18':print(*r.values(),flush=True)
    for radius in (36,48,60):
        code=(stereo/'ShortVisualTrack.cs').read_text(encoding='utf-8-sig')
        code=replace_once(code,'Radius = 36,',f'Radius = {radius},')
        import re
        code=re.sub(r'const float MaxGap = [\d.]+f;', 'const float MaxGap = .80f;',code)
        code=re.sub(r'const int MaxAttempts = \d+;', 'const int MaxAttempts = 16;',code)
        (temp/'Trial.cs').write_text(code,encoding='utf8')
        for v in pairs:
            compile_and_run('Local',[temp/'Trial.cs',stereo/'LighterAppearanceTrack.cs',here/'Local.cs'],
                f'gray{v}.bin',f'local{v}.csv',f'track{v}r{radius}.csv')
