from assemble_six_r2 import Path, DST, ZipFile, Image, BytesIO, json, sha, digest, lab, CLASSES, Counter
from PIL import ImageDraw
from score_six_boxes import score,iou
from itertools import combinations
import sys
sys.path.insert(0,'object-detection-demo')
from scene_protocol import suppress_overlaps
evidence=Path('Reports/six-r2-groups-20261218/paired.json')
d=json.loads(evidence.read_bytes())
d=d['replay']
run='six-win-compare-replay-overlap-r2-20261218-2'
file=Path('.codex-tmp/yolo-training/artifacts')/run/'report.json'
res=json.loads(file.read_bytes())
def keep(pred,labels):
    items=[dict(x1=b[0],y1=b[1],x2=b[2],y2=b[3],confidence=v,index=i,**{'class':c}) for i,(c,v,b) in enumerate(pred)]
    return [v['index'] for v in suppress_overlaps(items,labels)]

assert __debug__ and digest(evidence)=='a5f75d73d653b52913d47857d40da7d0defaa8720d8956c10e4adf8265dd668f'
assert digest(file)=='2a888689253a28877650e92f949250605a3ee1afc8b9c334a55379f1f59cfe92'
assert res['archive']==digest(DST)==d['archive']
assert all(res[x]==d[x] for x in ('inputs','settings','fits','torch','ultralytics'))
for k,h in d['inputs'].items():
    assert digest(Path('Tools' if k=='score_six_boxes.py' else 'object-detection-demo')/k)==h
log=Path('Reports')/run/'resources.json'
mon=json.loads(log.read_bytes())
assert mon['exitCode']==0 and not mon['guardStop']
assert mon['runnerSha256']==res['runner']==digest(Path('Tools/replay_r2_overlap.py'))
assert mon['launcherSha256']==digest(Path('Tools/replay_r2_overlap_bounded.ps1'))
assert res['status']=='COMPARED_DEVELOPMENT_ONLY'
def assign(gt,pred,ids):
    free=set(range(len(gt)))
    result={}
    for i in sorted(ids,key=lambda n:-pred[n][1]):
        c,v,b=pred[i]
        overlap,j=max(((iou(b,gt[j][1]),j) for j in free if gt[j][0]==c),default=(0,None))
        if overlap>=.5:
            result[i]=j
            free.remove(j)
    return result

def read_gt(z,k,w,h,names):
    gt=[]
    for line in z.read(lab(k)).splitlines():
        c,x,y,a,b=map(float,line.split())
        gt.append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
    return gt

def tile(im,gt,pred,kept,title):
    row=Image.new('RGB',(900,222),'#161923')
    for n,boxes in enumerate([gt,pred,[pred[i] for i in kept]]):
        small=im.copy()
        small.thumbnail((298,197))
        g=ImageDraw.Draw(small)
        for j,item in enumerate(boxes):
            color='#ff4576' if n==1 and j not in kept else ['cyan','yellow','lime','orange'][j%4]
            xy=[a*b/c for a,b,c in zip(item[-1],small.size*2,im.size*2)]
            g.rectangle(xy,outline=color,width=2)
            g.text((xy[0]+2,xy[1]+1),item[0][:2],fill=color,stroke_width=1,stroke_fill='black')
        row.paste(small,(300*n,22))
        ImageDraw.Draw(row).text((300*n+1,2),[title,'raw / pink = removed','offline IoU > 0.5'][n],fill='white')
    return row

out=Path('Reports/r2-overlap-20261218')
out.mkdir(exist_ok=True)
report=dict(replay=digest(file),previous=digest(evidence),resources=digest(log),archive=digest(DST),
            acceptance=False,results={},changed=[],gt_overlap={})
tiles=[]
with ZipFile(DST) as z:
    for p,ex in res['profiles'].items():
        names=CLASSES[p]
        pairs=[]
        for k in z.namelist():
            if not k.startswith(p+'/') or '/images/' not in k:continue
            gt=read_gt(z,k,1,1,names)
            for (c,a),(cc,b) in combinations(gt,2):
                if c==cc:pairs.append((iou(a,b),k,c))
        report['gt_overlap'][p]=dict(pairs=len(pairs),maximum=max(pairs,default=None),above=sum(v>.5 for v,k,c in pairs))
        for mode,model in ex.items():
            frames=model['frames']
            valid={k for k in z.namelist() if k.startswith(p+'/valid/images/')}
            assert {k for k in frames if '/valid/' in k}==valid
            assert len(frames)==len(valid)+(3 if p=='room' else 0)
            if mode=='public':assert model['sha256']==digest(Path('object-detection-demo/yolov8n.pt'))
            else:assert model['sha256']==d['profiles'][p][mode]['sha256']
            for side in ('valid','train'):
                if p!='room' and side=='train':continue
                tag='/'.join((p,mode,side))
                stats=report['results'][tag]=dict(weights=model['sha256'],before={c:Counter() for c in names},
                    after={c:Counter() for c in names},lost=[],gained=[],images=0)
                for k,r in sorted(frames.items()):
                    if r['split']!=side:continue
                    stats['images']+=1
                    assert k.split('/')[1]==side
                    raw=z.read(k)
                    assert sha(raw)==r['image']
                    im=Image.open(BytesIO(raw)).convert('RGB')
                    gt=read_gt(z,k,*im.size,names)
                    pred=r['detections']
                    if mode!='public' and side=='valid':assert pred==d['profiles'][p][mode]['frames'][k]['detections']
                    ids=list(range(len(pred)))
                    kept=keep(pred,names)
                    assert keep(pred,[])==ids
                    for c in names:
                        assert keep(pred,[c])==[i for i in ids if pred[i][0]!=c or i in kept]
                    before=score(names,gt,pred)
                    assert before==r['counts']
                    after=score(names,gt,[pred[i] for i in kept])
                    for c in names:
                        stats['before'][c].update(before[c])
                        stats['after'][c].update(after[c])
                    if kept==ids and side=='valid':continue
                    a=assign(gt,pred,ids)
                    b=assign(gt,pred,kept)
                    for field,missing in [('lost',set(a.values())-set(b.values())),('gained',set(b.values())-set(a.values()))]:
                        stats[field].extend([k,j,gt[j][0]] for j in sorted(missing))
                    report['changed'].append(dict(tag=tag,key=k,image=r['image'],gt=gt,pred=pred,kept=kept,before=a,after=b))
                    if kept!=ids or mode=='r2':tiles.append(tile(im,gt,pred,kept,mode+' '+Path(k).stem))
                if side=='valid':assert stats['before']==model['classes']
                print(tag,*[tuple(sum(stats[f].values(),Counter())[i] for i in ('tp','fp','fn')) for f in ('before','after')],stats['lost'])
for n in range(0,len(tiles),5):
    batch=tiles[n:n+5]
    page=Image.new('RGB',(900,222*len(batch)))
    for j,row in enumerate(batch):page.paste(row,(0,j*222))
    page.save(Path('.codex-tmp')/f'overlap-r2-{n}.jpg',quality=95)
data=json.dumps(report,indent=2,sort_keys=True).encode()+b'\n'
dest=out/'delta.json'
if not dest.exists():dest.write_bytes(data)
assert dest.read_bytes()==data
print(sha(data),report['gt_overlap'],len(tiles))
