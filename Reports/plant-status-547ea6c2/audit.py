from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
e=json.loads((d/'checks.json').read_bytes())
for name in ['trace.txt','result.txt','live-picf-replies.jsonl','main-flower-0.png','main-plant-0.png','scatter.png','return.png','flower-rest.png','voice-open.png']:
 assert hashlib.sha256((d/name).read_bytes()).hexdigest()==e['hashes'][name]
for path in ['Assets/Scripts/Perception/ParkSharedInterface.cs','Assets/Editor/CalibratedRoomMagicChainChecks.cs']:
 p=d/'Shift.cs.txt' if path.startswith('Assets/Editor/') else d.parents[1]/path
 assert hashlib.sha256(p.read_bytes()).hexdigest()==e['sources'][path]
rows=list(map(json.loads,(d/'live-picf-replies.jsonl').read_bytes().splitlines()))
trace=(d/'trace.txt').read_text(encoding='utf-8-sig').splitlines()
left,right=e['orderedIds']
assert len(rows)==207
for n,f in enumerate(rows,1):
 assert f['frame_id']==n and f['status']=='OK' and f['scene']=='discovery'
 boxes=sorted(f['detections'],key=lambda b:b['centerX'])
 if n%2:
  assert not boxes and f['weights_sha256']==e['inputs']['weights/best_yolo26n_assgn2_v6_50e.pt']
 else:
  assert f['weights_sha256']==e['inputs']['yolov8n.pt'] and boxes[0]['instance_id']==left
  if n==24:assert len(boxes)==1 and boxes[0]['confidence']>.65
  else:assert boxes[-1]['instance_id']==right
assert all('TrackingLabel '+str(n)+' tracked=1 '+right in trace for n in (10,11))
assert 'Mask recovered 30 '+right in trace and 'Blocked 24 '+right in trace
actors=[l.split() for l in trace if l.startswith('Actor ')]
assert len(actors)==204
for n,a in enumerate(actors,4):
 visible=n>=8 and not (24<=n<30 or 185<=n<190)
 assert a[1:3]==[str(n),right] and a[4:7]==[str(visible),str(n>8),str(visible)]
 if not visible:assert a[7]=='0'
assert [a[3] for a in actors[20:27]]==list('0011223')
assert [l.split()[1] for l in trace if l.startswith('Accepted ')]==['Appearance']+['Appearance','Agency','Rule','Deconstruction']*2+['Agency']
print('PASS 207 replies, 204 actor samples, same ID, 10 actions')
