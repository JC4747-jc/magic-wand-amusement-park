from pathlib import Path
import json, hashlib, ast

base=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

results={}
for tag in ('prior','fixed'):
    path=base/(base.name+'-'+tag)
    manifest=read(path/'inputs.json')
    resources=read(path/'resources.json')
    assert resources['samples'] and not resources['guards']
    rows=read(path/'rows.json')
    assert len(rows)==143
    if tag=='prior':
        original=manifest
        reference=rows
    else:
        assert manifest['frames']==original['frames']
        assert {n for n,v in manifest['files'].items() if original['files'][n]!=v}=={'scene_protocol.py'}
    ids=set()
    pairs=[]
    extras=[]
    for i,row in enumerate(rows):
        f=row['reply']
        assert f['frame_id']==i+1 and f['scene']=='plant' and f['status']=='OK'
        assert f['weights_sha256']==manifest['files']['yolov8n.pt']
        assert row['source']==reference[i]['source']
        dx,dy=ast.literal_eval(row['source'])
        boxes=f['detections']
        assert all(d['class']=='PottedPlant' for d in boxes)
        assert [d['bbox'] for d in boxes]==[d['bbox'] for d in reference[i]['reply']['detections']]
        assert len(boxes) in (2,3)
        if len(boxes)==3:
            extras.append(i+1)
        frame_ids={d['instance_id'] for d in boxes}
        assert len(frame_ids)==len(boxes)
        ids.update(frame_ids)
        pair=[]
        for cx in (325,458):
            d,=[b for b in boxes if abs(b['centerX']-dx-cx)<24]
            pair.append(d['instance_id'])
        pairs.append(pair)
    changes=[j+1 for j in range(1,len(pairs)) if pairs[j]!=pairs[j-1]]
    assert len(extras)==13
    if tag=='fixed':
        assert len(ids)==8 and changes==[107]
    else:
        assert len(ids)==283
    results[tag]=dict(allIds=len(ids),pairChanges=changes,extraFrames=extras,
                      protocol=manifest['files']['scene_protocol.py'],
                      hashes={p.name:sha(p) for p in path.glob('*.json')})
assert 'Ran 40 tests' in (base/'tests.txt').read_text()
assert (base/'tests.txt').read_text().strip().endswith('OK')
(base/'checks.json').write_bytes(json.dumps(results,indent=2).encode())
