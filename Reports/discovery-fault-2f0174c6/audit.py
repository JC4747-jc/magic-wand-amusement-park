from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent
root=d.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda n:json.loads((d/n).read_bytes())
svc=read('tcp.json')
src='2f0174c6990a5e4a76d3d7b8feb9ce872d7e2de9'
def git(n):return subprocess.check_output(['git','show',src+':'+n],cwd=root)
assert src==svc['source'] and len(svc['files'])==16 and not svc['stops'] and svc['exitCode']==0
for n,h in svc['files'].items():
 assert sha(git(n if n.startswith('Assets/') else 'object-detection-demo/'+n))==h
assert svc['log']==sha((d/'tcp.log').read_bytes()) and svc['tests']==sha((d/'tests.txt').read_bytes())
rows=read('responses.json')
packets=git('Reports/discovery-release-7a16cfe7/packets.txt').splitlines()[1:]
assert len(rows)==22
states=[x['state'] for x in rows]
first=states[1]['selected']
second=states[5]['active'][1]
third=states[-1]['reselected']
assert first and second and third and len({first,second,third})==3
faults=[]
for n,r in enumerate(rows,1):
 f,s=r['reply'],r['state']
 assert f['frame_id']==s['last']==n and f['scene']=='discovery'
 assert r['sha256']==packets[n-1].split()[-1].decode()
 if n>1:assert s['now']>states[n-2]['now'] and f['timestamp']>rows[n-2]['reply']['timestamp']
 if f['status']!='OK':
  assert f['status'].startswith('SCENE_NOT_CONFIGURED: missing weights') and not f['detections'] and not f.get('weights')
  faults.append(n)
 else:
  assert f['weights_sha256'] in (svc['files']['yolov8n.pt'],svc['files']['weights/best_yolo26n_assgn2_v6_50e.pt'])
 visible=[x for x in s['active'] if x]
 assert visible==([first] if n in (2,3) else [second] if n in (6,7) else [third] if n==22 else [])
 assert s['reselected']==(third if n==22 else None)
assert faults==[4,8,10,12,14,16,18]
for key,confirmed in [('selected',2),('simulatedDepth',6)]:
 released=next(x for x in states[confirmed:] if not x[key])
 assert all(s[key]==first for s in states[1:released['last']-1])
 assert all(s[key] is None for s in states[released['last']-1:])
 elapsed=released['now']-states[confirmed-1]['now']
 assert 2<=elapsed<2.5
 print(key,released['last'],round(elapsed,3))
print('PASS',faults,min(x['freeRAMGiB'] for x in svc['samples']))
