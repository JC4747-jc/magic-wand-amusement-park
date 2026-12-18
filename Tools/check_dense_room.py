"""Export portable diagnostics and verify per-object deltas against pinned labels."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
if not __debug__:raise RuntimeError('Assertions required')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
folder=Path('Reports/six-win-compare-dense-20261218-1')
root=Path('.codex-tmp/yolo-training')
src=root/'artifacts'/folder.name/'report.json'
d=read(src)
g=read(folder/'resources.json')
manifest=Path('Reports/room-dense-20261218/labels.json')
assert d['labels']==sha(manifest)
assert g['runnerSha256']==d['runner']==sha(Path('Tools/compare_train_dev.py'))
assert g['launcherSha256']==sha(Path('Tools/compare_six_bounded.ps1'))
assert g['exitCode']==0 and not g['guardStop'] and d['status']=='COMPARED_DEVELOPMENT_ONLY'
assert d['run_id']==g['runId']==folder.name and d['scope']=='HELD_DIAGNOSTIC_ONLY'
a,b=d['scenes']['8'],d['scenes']['16']
assert a['weight']==b['weight'] and a['fit']==b['fit']
assert a['profile']['max_det']==8 and b['profile']==dict(a['profile'],max_det=16)
for block in (a,b):
    path=Path(block['profile']['weights'])
    assert sha(path)==block['weight']
    block['profile']['weights']=path.relative_to(root.resolve()).as_posix()
def overlap(a,b):
    x,y,X,Y=a
    l,t,L,T=b
    inter=max(0,min(X,L)-max(x,l))*max(0,min(Y,T)-max(y,t))
    return inter/((X-x)*(Y-y)+(L-l)*(T-t)-inter)
def verify(row,field,key):
    left=set(range(len(row['gt'])))
    counts={n:dict(tp=0,fp=0,fn=0) for n in row[key]}
    extra=[]
    for j,(name,conf,box) in sorted(enumerate(row[field]),key=lambda t:-t[1][1]):
        v,i=max(((overlap(box,t),i) for i,(c,t) in enumerate(row['gt']) if i in left and c==name),default=(0,None))
        if v>=.5:
            counts[name]['tp']+=1
            left.remove(i)
        else:
            counts[name]['fp']+=1
            extra.append(j)
    for i in left:counts[row['gt'][i][0]]['fn']+=1
    assert counts==row[key]
    return sorted(left),extra
result=dict(raw_sha=sha(src),rows=[])
for r,x,y in zip(read(manifest)['records'],a['rows'],b['rows'],strict=True):
    assert x['id']==y['id']==r['id'] and x['image']==y['image']==r['sha256']
    assert x['gt']==y['gt']==[['chair' if i else 'dining table',box] for i,box in enumerate(r['boxes_xyxy'])]
    assert x['pred']==y['pred'][:8]
    for limit,row in [(8,x),(16,y)]:
        keep=[]
        for p in sorted(row['pred'],key=lambda p:-p[1]):
            if all(q[0]!=p[0] or overlap(q[2],p[2])<=.5 for q in keep):keep.append(p)
        assert sorted(keep)==sorted(row['filtered'])
        miss,extra=verify(row,'pred','counts')
        post,after=verify(row,'filtered','post')
        assert miss==post
        result['rows'].append(dict(id=r['id'],limit=limit,miss=miss,fp=extra,filtered_fp=after))
    im=Image.open(r['path']).convert('RGB')
    draw=ImageDraw.Draw(im)
    for i in post:draw.rectangle(y['gt'][i][1],outline='red',width=2)
    for j,p in enumerate(y['filtered']):draw.rectangle(p[2],outline='yellow' if j in after else 'cyan',width=2)
    im.save(root/'room-dense-20261218'/f"{r['id']}-pred.png")
for file,data in [('comparison.json',d),('delta.json',result)]:
    (folder/file).write_bytes((json.dumps(data,indent=2)+'\n').encode())
print(result,min(s['freeRAMGiB'] for s in g['samples']),max(s['ownedTreeRSSMiB'] for s in g['samples']))
