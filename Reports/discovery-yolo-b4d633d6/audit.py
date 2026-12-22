from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
e=json.loads((d/'checks.json').read_bytes())
for n in ['trace.txt','result.txt','main-plant-0.png','scatter.png','live-picf-replies.jsonl']:
    assert hashlib.sha256((d/n).read_bytes()).hexdigest()==e['hashes'][n]
read=lambda n:(d/n).read_text(encoding='utf-8-sig').splitlines()
trace=read('trace.txt')
frames=list(map(json.loads,read('live-picf-replies.jsonl')))
assert len(frames)==185
left,right=e['orderedIds']
extra=[]
for n,f in enumerate(frames,1):
    assert f['frame_id']==n and f['scene']=='discovery' and f['status']=='OK'
    boxes=f['detections']
    if n%2:
        assert boxes==[] and f['weights_sha256']==e['inputs']['weights/best_yolo26n_assgn2_v6_50e.pt']
        continue
    assert f['weights_sha256']==e['inputs']['yolov8n.pt']
    boxes=sorted(boxes,key=lambda b:b['centerX'])
    assert len(boxes) in (2,3) and boxes[0]['instance_id']==left and boxes[-1]['instance_id']==right
    if len(boxes)==3:extra.append(n)
assert len(extra)==15 and extra==e['extraFrames']
assert 'Choose 2 '+right in trace
actors=[x.split() for x in trace if x.startswith('Actor ')]
assert len(actors)==182
for n,row in enumerate(actors,4):
    votes=min(3,(n-162 if n>=163 else n-2)//2)
    assert row[1:7]==[str(n),right,str(votes),str(votes==3),str(n>8),str(votes==3)]
    if votes<3:assert row[7]=='0'
assert [x.split()[1] for x in trace if x.startswith('Accepted ')]==['Appearance','Agency','Rule','Deconstruction']*2+['Agency']
assert [x for x in trace if x.startswith('TrackingLabel ')]==['TrackingLabel 10','TrackingLabel 11']
assert 'Busy plant switching blocked' in trace
assert len([x for x in trace if x.startswith('Hit9 ')])==3
assert hashlib.sha256((d/'Shift.cs.txt').read_bytes()).hexdigest()==e['sources']['Assets/Editor/CalibratedRoomMagicChainChecks.cs']
for n in (160,162,164,166,168):
    score=max(frames[n-1]['detections'],key=lambda b:b['centerX'])['confidence']
    assert .5<=score<.65
assert frames[167]['timestamp']-frames[157]['timestamp']>2000
print('PASS 185 frames, 15 extra boxes, 182 actor samples, recovery 168, nine spells')
