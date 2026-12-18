"""Export portable diagnostics and verify per-object deltas against pinned labels."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
if not __debug__:raise RuntimeError('Assertions required')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
folder=Path('Reports/six-win-compare-denseplant-20261218-1')
root=Path('.codex-tmp/yolo-training')
src=root/'artifacts'/folder.name/'report.json'
d=read(src)
g=read(folder/'resources.json')
manifest=Path('Reports/plant-dense-20261218/labels.json')
assert d['labels']==sha(manifest)
assert g['runnerSha256']==d['runner']==sha(Path('Tools/compare_train_dev.py'))
assert g['launcherSha256']==sha(Path('Tools/compare_six_bounded.ps1'))
assert g['exitCode']==0 and not g['guardStop'] and d['status']=='COMPARED_DEVELOPMENT_ONLY'
assert d['run_id']==g['runId']==folder.name and d['scope']=='PARTIAL_TARGETS_ONLY'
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
def verify(row,field):
    left=set(range(len(row['gt'])))
    for name,conf,box in sorted(row[field],key=lambda t:-t[1]):
        assert name=='PottedPlant'
        v,i=max(((overlap(box,t),i) for i,(c,t) in enumerate(row['gt']) if i in left),default=(0,None))
        if v>=.5:left.remove(i)
    return sorted(i+1 for i in left)

result=dict(raw_sha=sha(src),scope='Target recall only. No background or precision inference.',rows=[])
for r,x,y in zip(read(manifest)['records'],a['rows'],b['rows'],strict=True):
    assert x['id']==y['id']==r['id'] and x['image']==y['image']==r['sha256']==sha(Path(r['path']))
    assert x['gt']==y['gt']==[['PottedPlant',box] for box in r['boxes_xyxy']]
    assert x['pred']==y['pred'][:8]
    for limit,row in [(8,x),(16,y)]:
        keep=[]
        for p in sorted(row['pred'],key=lambda p:-p[1]):
            if all(overlap(q[2],p[2])<=.5 for q in keep):keep.append(p)
        assert sorted(keep)==sorted(row['filtered'])
        miss=verify(row,'pred')
        post=verify(row,'filtered')
        result['rows'].append(dict(id=r['id'],limit=limit,targets=len(row['gt']),returned=len(row['pred']),
                                  miss=miss,filtered_miss=post))
    im=Image.open(r['path']).convert('RGB')
    draw=ImageDraw.Draw(im)
    for j,p in enumerate(y['filtered']):draw.rectangle(p[2],outline='cyan',width=2)
    for i in post:draw.rectangle(y['gt'][i-1][1],outline='red',width=2)
    im.thumbnail((510,440))
    im.save(root/'plant-dense-20261218'/f"{r['id']}-pred.png")
for file,data in [('comparison.json',d),('delta.json',result)]:
    (folder/file).write_bytes((json.dumps(data,indent=2)+'\n').encode())
print(result,min(s['freeRAMGiB'] for s in g['samples']),max(s['ownedTreeRSSMiB'] for s in g['samples']))
