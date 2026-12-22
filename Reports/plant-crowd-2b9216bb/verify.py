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
runs={}
for lab in ['prior','current','close']:
    path=base/(base.name+'-'+lab)
    inputs=load(path/'inputs.json')
    frames=inputs['frames']
    rows=load(path/'rows.json')
    stats=load(path/'resources.json')
    assert not stats['guards'] and stats['samples']
    assert len(rows)==len(frames)==(8 if lab=='close' else 100)
    assert [x['source'] for x in rows]==list(frames)
    if lab=='prior':
        original=inputs
        reference={}
    if lab=='current':
        assert frames==original['frames']
        assert {k for k,v in inputs['files'].items() if original['files'][k]!=v}=={'scene_router.py','test_scene_router.py'}
        current=inputs
    if lab=='close':
        assert inputs['files']==current['files'] and inputs['source']==current['source']
        assert {v['photo'] for v in frames.values()}=={current['frames']['wiki-109899304-90']['photo']}
    metrics={}
    for index,x in enumerate(rows,1):
        k=x['source']
        f=x['reply']
        m=frames[k]
        assert f['frame_id']==index and f['scene']=='plant' and f['status']=='OK'
        assert f['weights_sha256']==inputs['files']['yolov8n.pt']
        assert (f['width'],f['height'])==(640,480)
        assert all(t['class']=='PottedPlant' and t['target_scene']=='plant' for t in f['detections'])
        preds=[t['bbox'] for t in f['detections']]
        if lab=='prior':reference[k]=preds
        if lab=='current':assert preds==reference[k],k
        metrics[k]=[len(m['boxes']),len(preds),count(m['boxes'],preds)]
    summary={}
    for q in (90,80):
        group={k:v for k,v in metrics.items() if frames[k]['quality']==q}
        assert len(group)==(4 if lab=='close' else 50)
        if lab!='close':
            assert len({frames[k]['photo'] for k in group})==50
        summary[q]=dict(totals=list(map(sum,zip(*group.values()))),crowd={k:v for k,v in group.items() if v[0]>=3})
    runs[lab]=dict(source=inputs['source'],sha256={p.name:sha(p) for p in path.glob('*.json')},
                   minSampleFreeGiB=min(x[1] for x in stats['samples']),summary=summary)
(base/'checks.json').write_bytes(json.dumps(runs,indent=2).encode())
