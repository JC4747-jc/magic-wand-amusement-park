"""Compare the discovery responses with the direct plant model responses."""
from pathlib import Path
import json, hashlib
d=Path(__file__).resolve().parent
probe=d/(d.name+'-probe')
direct=d.parent/'plant-pair-2b9216bb'/'plant-pair-2b9216bb-pc2'
def read(p):
    return json.loads(p.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
a=read(probe/'inputs.json')
b=read(direct/'inputs.json')
live=read(d/'checks.json')
assert a['source']==live['parent']
assert a['files']==b['files']==live['inputs']
assert a['frames']==b['frames'] and a['photo']==b['photo']
res=read(probe/'resources.json')
assert not res['guards'] and res['samples']
rows=read(probe/'rows.json')
old=read(direct/'rows.json')
assert len(rows)==84 and len(old)==42
pairs=[]
for i,x in enumerate(rows):
    s,j=divmod(i,42)
    f=x['reply']
    assert f['status']=='OK' and x['session']==s and f['scene']=='discovery'
    assert f['frame_id']==j+1 and f['discovery_model_budget']==1
    assert x['source']==old[i//2]['source']
    if j%2==0:
        assert f['weights_sha256']!=a['files']['yolov8n.pt'] and not f['detections']
        continue
    assert f['weights_sha256']==a['files']['yolov8n.pt']
    def ordered(frame):
        return sorted(frame['detections'],key=lambda t:t['centerX'])
    boxes=ordered(f)
    assert len(boxes)==2
    assert all(t['class']=='PottedPlant' and t['target_scene']=='plant' for t in boxes)
    assert [t['bbox'] for t in boxes]==[t['bbox'] for t in ordered(old[i//2]['reply'])]
    ids=[t['instance_id'] for t in boxes]
    assert all(ids) and ids[0]!=ids[1]
    if j==1:
        pairs.append(ids)
    assert ids==pairs[s]
assert set(pairs[0]).isdisjoint(pairs[1])
record=dict(source=a['source'],sessions=pairs,requests=len(rows),plantFrames=len(old),
            direct=sha(direct/'rows.json'),capture=sha(probe/'rows.json'),unity=sha(d/'checks.json'),
            minSampleFreeGiB=min(x[1] for x in res['samples']))
(d/'discovery.json').write_bytes(json.dumps(record,indent=2).encode())
