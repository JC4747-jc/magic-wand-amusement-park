from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parent
e=json.loads((d/'checks.json').read_bytes())
for name in ('trace.txt','live-picf-replies.jsonl','main-plant-0.png','scatter.png','result.txt'):
    assert hashlib.sha256((d/name).read_bytes()).hexdigest()==e['hashes'][name]
assert hashlib.sha256((d/'server.py').read_bytes()).hexdigest()==e['replay']
source=json.loads((d.parent/'discovery-lock-0507415a'/'frames.json').read_bytes())[6:8]
frames=[json.loads(x) for x in (d/'live-picf-replies.jsonl').read_text().splitlines()]
assert len(frames)==183
for n,f in enumerate(frames,1):
    assert f==dict(source[(n-1)%2]['reply'],frame_id=n,timestamp=f['timestamp'])
    if n>1:assert f['timestamp']>frames[n-2]['timestamp']
trace=(d/'trace.txt').read_text(encoding='utf-8-sig').splitlines()
right=max(frames[1]['detections'],key=lambda x:x['centerX'])['instance_id']
assert 'Choose 2 '+right in trace
actors=[x.split() for x in trace if x.startswith('Actor ')]
assert len(actors)==180
for n,row in enumerate(actors,4):
    votes=min(3,(n-160 if n>=161 else n-2)//2)
    assert row[1:7]==[str(n),right,str(votes),str(votes==3),str(n>8),str(votes==3)]
    if votes<3:assert row[7]=='0'
assert [x.split()[1] for x in trace if x.startswith('Accepted ')]==['Appearance','Agency','Rule','Deconstruction']*2+['Agency']
print('PASS Discovery replay, 183 responses, 180 actor samples, nine actions')
assert [x for x in trace if x.startswith('TrackingLabel ')]==['TrackingLabel 10','TrackingLabel 11']
hits=[x for x in trace if x.startswith('Hit9 ')]
assert len(hits)==4 and sum(x.startswith('Hit9 PottedPlant ') for x in hits)==2
assert hits[-2:]==['Hit9 Plant effects','Hit9 Particle flower']
assert 'Busy plant switching blocked' in trace
assert hashlib.sha256((d/'Shift.cs.txt').read_bytes()).hexdigest()==e['sources']['Assets/Editor/CalibratedRoomMagicChainChecks.cs']
print('PASS two label samples and four nine-point ray checks')
