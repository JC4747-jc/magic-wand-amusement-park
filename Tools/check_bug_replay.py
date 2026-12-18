"""Recount raw and filtered insect detections. Render local-only inspection sheets."""
import json,hashlib,zipfile,io
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from collections import Counter
if not __debug__:raise RuntimeError('Assertions required')
run='six-win-compare-bugaudit-20261218-1'
folder=Path('Reports')/run
root=Path('.codex-tmp/yolo-training')
store=root/'artifacts'
local=Path('.codex-tmp/bugs-lineage')
local.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
source=folder/'comparison.json'
d=read(source)
guard=read(folder/'resources.json')
assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and guard['exitCode']==0 and guard['guardStop'] is None
assert guard['runnerSha256']==d['runner']==sha(Path('Tools/compare_bug_dev.py'))
assert guard['launcherSha256']==sha(Path('Tools/compare_six_bounded.ps1'))
prior=store/'six-win-compare-transfer-bugs-20261218/report.json'
assert sha(prior)==d['prior']
old=read(prior)['profiles']['bugs']['candidate']['frames']
rows=d['rows']
assert len(set(r['image'] for r in rows))==len(rows)==199
assert len(old)==16
def overlap(a,b):
    l,t,r,u=a
    x,y,X,Y=b
    inter=max(0,min(r,X)-max(l,x))*max(0,min(u,Y)-max(t,y))
    return inter/((r-l)*(u-t)+(X-x)*(Y-y)-inter)
for i,row in enumerate(rows):
    assert i==row['index']
    if row['split']=='valid':assert old[row['key']]['detections']==row['raw']
    keep=[]
    for p in sorted(row['raw'],key=lambda x:-x[1]):
        if all(q[0]!=p[0] or overlap(q[2],p[2])<=.5 for q in keep):keep.append(p)
    assert sorted(keep)==sorted(row['filtered'])
    for mode,field in [('counts','raw'),('after','filtered')]:
        for kind in ['Spider','Cockroach']:
            boxes=[b for c,b in row['gt'] if c==kind]
            tp=fp=0
            for c,conf,b in sorted(row[field],key=lambda x:-x[1]):
                if c!=kind:continue
                scores=[overlap(b,x) for x in boxes]
                if max(scores,default=0)>=.5:
                    tp+=1
                    boxes.pop(scores.index(max(scores)))
                else:fp+=1
            assert row[mode][kind]==dict(tp=tp,fp=fp,fn=len(boxes))

def summary(g):
    return dict(images=len(g),empty=sum(not r['gt'] for r in g),empty_hits=sum(bool(r['raw']) and not r['gt'] for r in g),
                **{m:{c:{k:sum(r[m][c][k] for r in g) for k in ['tp','fp','fn']} for c in ['Cockroach','Spider']} for m in ['counts','after']})

stats={s:summary([r for r in rows if r['split']==s]) for s in ('train','valid','unassigned')}
stats['small_train']=summary([r for r in rows if r['small'] and r['split']=='train'])
groups=dict(miss=[r for r in rows if any(v['fn'] for v in r['after'].values())],
            duplicates=[r for r in rows if r['raw']!=r['filtered']])
sheets={}
with zipfile.ZipFile(root/'six-dev-650-r2-20261218.zip') as z:
    for group,subset in groups.items():
        page=Image.new('RGB',(1050,286*((len(subset)+2)//3)),'#151b22')
        for j,r in enumerate(subset):
            if r['split']=='unassigned':
                raw=(root/'bugs-inat-field-context-20261123/frames'/(r['key']+'.jpg')).read_bytes()
            else:
                raw=z.read('bugs/'+r['split']+'/images/'+r['key']+'.jpg')
            assert hashlib.sha256(raw).hexdigest()==r['image']
            im=Image.open(io.BytesIO(raw)).convert('RGB')
            tile=ImageOps.contain(im,(345,258))
            pen=ImageDraw.Draw(tile)
            boxes=[(b,'#00ffff') for c,b in r['gt']]+[(p[-1],'#ffcb22' if p in r['filtered'] else '#ff3270') for p in r['raw']]
            for b,color in boxes:
                pen.rectangle([round(v*tile.size[k%2]/im.size[k%2]) for k,v in enumerate(b)],outline=color,width=1)
            x,y=j%3*350,j//3*286
            page.paste(tile,(x,y+21))
            ImageDraw.Draw(page).text((x+2,y+2),str(r['index'])+' '+r['key'],fill='white')
        path=local/(group+'.png')
        page.save(path)
        sheets[group]=dict(sha256=sha(path),indices=[r['index'] for r in subset])
print(sheets)
print(min(r['freeRAMGiB'] for r in guard['samples']),max(r['ownedTreeRSSMiB'] for r in guard['samples']))
print([round(overlap(b,rows[-1]['raw'][0][2]),4) for c,b in rows[-1]['gt']])
(local/'recount.json').write_bytes(json.dumps(dict(source=sha(source),stats=stats,sheets=sheets),indent=2).encode())

