from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
checks=json.loads((d/'checks.json').read_bytes())
for name in ('live-picf-replies.jsonl','trace.txt','result.txt','main-plant-0.png','scatter.png'):
    assert hashlib.sha256((d/name).read_bytes()).hexdigest()==checks['hashes'][name]
frames=[json.loads(line) for line in (d/'live-picf-replies.jsonl').read_text('utf-8-sig').splitlines()]
trace=(d/'trace.txt').read_text('utf-8-sig').splitlines()
states={int(l.split()[1]):l.split()[2:] for l in trace if l.startswith('Motion ')}
assert len(frames)==175 and set(states)==set(range(4,176))
pairs=set()
extra=[]
for i,f in enumerate(frames):
    n=i+1
    assert f['frame_id']==n and f['scene']=='plant' and f['status']=='OK'
    assert f['weights_sha256']==checks['inputs']['yolov8n.pt']
    boxes=f['detections']
    assert len(boxes)==len(set(t['instance_id'] for t in boxes)) in (2,3)
    if len(boxes)==3:
        extra.append(n)
    dx=4*min(i%10,10-i%10)
    pair=[]
    for center in (325,458):
        box,=[b for b in boxes if abs(b['centerX']-center-dx)<24]
        pair.append(box['instance_id'])
    pairs.add(tuple(pair))
    if n>=4:
        actor,shift,tracked=states[n]
        assert actor==pair[1] and float(shift)<.18
        assert tracked==('False' if n in (156,157) else 'True')
assert len(pairs)==1 and extra==checks['extraFrames'] and len(extra)==35
assert max(float(row[1]) for row in states.values())==checks['maxShiftMetres']
assert [l.split()[1] for l in trace if l.startswith('Accepted ')]==['Appearance','Agency','Rule','Deconstruction']*2+['Agency']
print('PASS 175 replies, stable right selection, two pending frames after expiry')

rosters={}
actors={}
for line in trace:
    row=line.split()
    if not row or row[0] not in ('Actor','Roster'):continue
    n=int(row[1])
    if row[0]=='Roster':
        assert n not in rosters
        rosters[n]=int(row[2])
    else:
        assert (n,row[2]) not in actors
        actors[n,row[2]]=row[3:]
assert set(rosters)==set(range(1,176))
left,right=next(iter(pairs))
ghost,={b['instance_id'] for f in frames for b in f['detections'] if b['instance_id'] not in (left,right)}
assert len(actors)==sum(rosters.values())==522
for n,count in rosters.items():
    assert count==(2 if n<4 else 3)
    for k in (left,right):
        votes,tracked,selected,visible,renderers=actors[n,k]
        assert tracked==visible==str(n not in (1,2,156,157))
        assert selected==str(k==right and n>=4)
    if n>=4:
        assert actors[n,ghost]==[str(int(n in extra)),'False','False','False','0']
print('PASS 522 actor records, third actor pending or reset, never tracked or enabled')
