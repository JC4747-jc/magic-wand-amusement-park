from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent
read=lambda n:json.loads((d/n).read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
svc=read('tcp.json')
assert not svc['stops'] and svc['exitCode']==0 and len(svc['files'])==14
assert sha((d/'tests.txt').read_bytes())==svc['tests'] and sha((d/'tcp.log').read_bytes())==svc['log']
def blob(p):return subprocess.check_output(['git','show',svc['source']+':'+p],cwd=d.parents[1])
for k,v in svc['files'].items():assert sha(blob('object-detection-demo/'+k))==v
prior='Reports/discovery-release-7a16cfe7/'
packets=blob(prior+'packets.txt').splitlines()[1:]
baseline=list(map(json.loads,blob(prior+'live-picf-replies.jsonl').splitlines()))
rows=read('responses.json')
assert len(rows)==len(packets)==len(baseline)==80
mapped={}
extras=[]
for i,(x,b,p) in enumerate(zip(rows,baseline,packets),1):
 f=x['reply']
 assert p.split()[2].decode()==x['sha256'] and f['frame_id']==i and f['status']=='OK'
 if i>1:assert f['timestamp']>rows[i-2]['reply']['timestamp']
 b['timestamp']=f['timestamp']
 assert len(b['detections'])==len(f['detections'])
 for old,new in zip(b['detections'],f['detections']):
  a,c=old['instance_id'],new['instance_id']
  assert a.split(':')[1:]==c.split(':')[1:] and mapped.setdefault(a,c)==c
  old['instance_id']=c
 assert b==f,i
 if i%2:continue
 assert f['weights_sha256']==svc['files']['yolov8n.pt']
 det=sorted(f['detections'],key=lambda y:y['centerX'])
 if i==2:left,right=[y['instance_id'] for y in det]
 assert det[0]['instance_id']==left and det[0]['centerX']<390
 if 24<=i<=55:assert len(det)==1
 else:
  if i==56:
   restored=det[-1]['instance_id']
   assert restored not in (left,right)
  assert det[-1]['centerX']>430 and det[-1]['instance_id']==(right if i<24 else restored)
  if len(det)>2:extras.append(i)
duration=rows[55]['reply']['timestamp']-rows[23]['reply']['timestamp']
assert duration>=5000 and len(set(mapped.values()))==len(mapped)
print(duration,extras,max(x['rttMs'] for x in rows),min(x['freeRAMGiB'] for x in svc['samples']))
