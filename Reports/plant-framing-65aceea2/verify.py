from pathlib import Path
import json, hashlib
base=Path(__file__).resolve().parent
def load(p):
    return json.loads(p.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def iou(a,b):
    def area(box):
        x,y,u,v=box
        return max(0,u-x)*max(0,v-y)
    inter=area([max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])])
    return inter/(area(a)+area(b)-inter)
def count(gt,preds):
    owners={}
    def assign(i,seen):
        for j,b in enumerate(gt):
            if j in seen or iou(preds[i],b)<.5:
                continue
            seen.add(j)
            if j not in owners or assign(owners[j],seen):
                owners[j]=i
                return True
        return False
    return sum(assign(i,set()) for i in range(len(preds)))
assert count([[0,0,5,5]],[[0,0,5,5]]*2)==1
assert count([[0,0,6,5],[3,0,9,5]],[[1,0,8,5],[0,0,6,5]])==2
import subprocess,datetime
lab=base/(base.name+'-paired')
inputs=load(lab/'inputs.json')
frames=inputs['frames']
rows=load(lab/'rows.json')
stats=load(lab/'resources.json')
assert not stats['guards'] and stats['samples']
assert len(frames)==len(rows)==100
for name,digest in inputs['files'].items():
    data=subprocess.check_output(['git','show',inputs['source']+':object-detection-demo/'+name])
    assert hashlib.sha256(data).hexdigest()==digest
origin=base.parent/'plant-crowd-2b9216bb'/'plant-crowd-2b9216bb-current'/'inputs.json'
old=load(origin)['frames']
pairs={}
for n,(k,x) in enumerate(zip(frames,rows),1):
    f=x['reply']
    m=frames[k]
    assert k==x['source'] and f['frame_id']==n and f['status']=='OK' and f['scene']=='plant'
    assert f['weights_sha256']==inputs['files']['yolov8n.pt'] and (f['width'],f['height'])==(640,480)
    assert all(t['class']=='PottedPlant' and t['target_scene']=='plant' for t in f['detections'])
    id_,factor=k.rsplit('-',1)
    gt=m['boxes']
    prior=old[id_+'-90']
    assert prior['boxes']==gt and prior['photo']==m['photo']
    dx,dy=m['dx'],m['dy']
    assert (dx,dy)==((0,0) if factor=='1' else (107,80))
    if not dx:assert prior['jpeg']==m['jpeg']
    preds=[[dx+x1*(640-2*dx)/640,dy+y1*(480-2*dy)/480,dx+x2*(640-2*dx)/640,dy+y2*(480-2*dy)/480] for x1,y1,x2,y2 in (t['bbox'] for t in f['detections'])]
    central=[b for b in gt if b[0]>=107 and b[1]>=80 and b[2]<=533 and b[3]<=400]
    pairs.setdefault(id_,{})[factor]=[len(gt),len(preds),count(gt,preds),len(central),count(central,preds)]
assert len(pairs)==50
def summary(group):
    def total(f):return [sum(z[f][i] for z in group) for i in range(5)]
    return dict(images=len(group),full=total('1'),crop=total('1.5'),
                gained=sum(z['1'][2]<z['1.5'][2] for z in group),lost=sum(z['1'][2]>z['1.5'][2] for z in group))
metrics={k:summary([z for z in pairs.values() if pred(z['1'])]) for k,pred in {
    'all':lambda z:True,'multiple':lambda z:z[0]>1,'inside':lambda z:z[0]==z[3]>0,
    'clipped':lambda z:z[0]>z[3]}.items()}
print(metrics,pairs['wiki-109899304'])
result=dict(source=inputs['source'],time=datetime.datetime.now().astimezone().isoformat(),minGiB=min(x[1] for x in stats['samples']),original=sha(origin),metrics=metrics,pairs=pairs,files={p.name:sha(p) for p in [*lab.glob('*.json'),base/'run.py',base/'verify.py']})
(base/'checks.json').write_bytes(json.dumps(result,indent=2).encode())
