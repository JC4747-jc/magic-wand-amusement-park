from pathlib import Path
import json, hashlib, statistics
d=Path(__file__).parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
evidence=[]
for n in (1,2,3):
    lab=d/(d.name+'-pc'+str(n))
    inputs=read(lab/'inputs.json')
    rows=read(lab/'rows.json')
    stats=read(lab/'resources.json')
    assert not stats['guards'] and stats['samples']
    if n==1:
        initial=inputs
    if n==2:
        assert inputs['frames']==initial['frames']
        assert {k for k,v in initial['files'].items() if inputs['files'][k]!=v}=={'scene_router.py','test_scene_router.py'}
        candidate=inputs
    if n==3:
        assert inputs['files']==candidate['files'] and inputs['frames']['0']!=initial['frames']['0']
    assert inputs['photo']==initial['photo'] and inputs['source']==initial['source']
    sessions=[set(),set()]
    size=37 if n==3 else 21
    assert len(rows)==size*2
    extra=[]
    for i,x in enumerate(rows):
        f=x['reply']
        assert x['session']==i//size and f['frame_id']==1+i%size
        assert f['status']=='OK' and f['scene']=='plant' and f['weights_sha256']==inputs['files']['yolov8n.pt']
        dets=sorted(f['detections'],key=lambda b:b['centerX'])
        ids=[b['instance_id'] for b in dets]
        assert len(ids)==len(set(ids)) and all(ids)
        assert all(b['target_scene']=='plant' and b['class']=='PottedPlant' for b in dets)
        if len(ids)!=2:
            extra.append((x['session'],f['frame_id']))
        if n>1:
            assert len(ids)==2
            assert all(abs(b['centerX']-x['source']-cx)<20 for b,cx in zip(dets,[325,458]))
            if i%size==0:
                pair=ids
            assert ids==pair
        sessions[x['session']].update(ids)
    assert sessions[0].isdisjoint(sessions[1])
    assert [len(s) for s in sessions]==([31,31] if n==1 else [2,2])
    assert extra==([(0,7),(0,15),(1,7),(1,15)] if n==1 else [])
    evidence.append(dict(run=lab.name,frames=len(rows),extra=extra,ids=[len(s) for s in sessions],
                         medianMs=statistics.median(x['elapsed'] for x in rows),
                         minFreeGiB=min(x[1] for x in stats['samples']),
                         raw={p:sha(lab/p) for p in ('inputs.json','resources.json','rows.json','service.log')}))
assert 'Ran 34 tests' in (d/'tests.txt').read_text() and (d/'tests.txt').read_text().strip().endswith('OK')
result=dict(source=initial['source'],original=initial['files'],candidate=candidate['files'],
            tests=sha(d/'tests.txt'),image=initial['photo'],runs=evidence)
(d/'checks.json').write_bytes(json.dumps(result,indent=2).encode())
