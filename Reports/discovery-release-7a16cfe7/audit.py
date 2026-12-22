from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def check(base,src):
 proof=json.loads((base/'verification.json').read_bytes())
 assert proof['mode']=='recorded' and proof['receiver']==sha(d.parents[1]/'Assets/Scripts/Perception/ParkStereoReceiver.cs')
 for name in ['result.txt','trace.txt','live-picf-replies.jsonl','new-pot.png','main-plant-0.png']:
  assert sha(base/name)==proof['hashes'][name]
 trace=(base/'trace.txt').read_text('utf-8-sig').splitlines()
 packets=(base/'packets.txt').read_text().splitlines()[1:]
 replies=list(map(json.loads,(base/'live-picf-replies.jsonl').read_bytes().splitlines()))
 assert len(replies)==len(packets)
 for n,(f,line) in enumerate(zip(replies,packets),1):
  assert line.split()[:2]==[str(n),str(f['timestamp'])]
  assert f==dict(src[n-1],frame_id=n,width=640,height=480,timestamp=f['timestamp'])
 assert [x.split()[1] for x in trace if x.startswith('Accepted ')]==['Appearance','Appearance']
 assert trace[-1].startswith('Recast ') or any(x.startswith('Recast ') for x in trace)
 return trace
rows=json.loads((d/'boxes.json').read_bytes())
assert sha(d/'boxes.json')==json.loads((d/'resources.json').read_bytes())['result']
assert rows[55]['elapsed']-rows[21]['elapsed']>3
trace=check(d,[x['reply'] for x in rows])
old,new=[x.split()[2] for x in trace if x.startswith('Choose ')]
assert old!=new
assert all('Wait '+str(i)+' - - 0' in trace for i in range(36,63))
assert all('Wait '+str(i)+' '+old+' '+old+' 0' in trace for i in range(24,36))
assert 'Choose 62 '+new in trace and 'Recast 80 '+new in trace
assert all(any(x.startswith('Actor '+str(n)+' '+new+' '+str(k)+' '+str(k==3)+' ') for x in trace) for n,k in [(64,1),(66,2),(68,3)])
assert all(len(x['reply']['detections'])==1 and x['reply']['detections'][0]['centerX']<390 for x in rows[23:55:2])
print('long mask OK')

previous=(d/'baseline-trace.txt').read_text('utf-8-sig').splitlines()
assert 'Wait 36 - '+old+' 0' in previous and 'Wait 62 - '+old+' 0' in previous
short=d.parent/'discovery-short-7a16cfe7'
source=d.parent/'plant-status-547ea6c2'/'live-picf-replies.jsonl'
assert sha(source)==json.loads((source.parent/'checks.json').read_bytes())['hashes'][source.name]
t=check(short,list(map(json.loads,source.read_bytes().splitlines())))
choices=[x.split()[2] for x in t if x.startswith('Choose ')]
assert len(choices)==1
identity=choices[0]
assert 'Mask recovered 30 '+identity in t and 'Recast 42 '+identity in t
for n in range(24,31):
 actor,=[x.split() for x in t if x.startswith('Actor '+str(n)+' ')]
 assert actor[2:7]==[identity,str((n-24)//2),str(n==30),'True',str(n==30)]
print('short mask OK')
