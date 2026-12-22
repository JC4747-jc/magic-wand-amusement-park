from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent
root=d.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
policy="Assets/Scripts/Perception/DiscoverySelection.cs"
source='33ebd907ec8288bdf19b6a8e86bbdf0d4a15907e'
def blob(name):return subprocess.check_output(['git','show',source+':'+name],cwd=root)
packets=blob('Reports/discovery-release-7a16cfe7/packets.txt').splitlines()[1:]
for prefix in ['before-','']:
 t=read(d/(prefix+'tcp.json'))
 assert not t['stops'] and t['exitCode']==0 and t['source']==source and len(t['files'])==16
 for key,value in t['files'].items():
  k=key if key.startswith('Assets/') else 'object-detection-demo/'+key
  assert value==sha((root/k).read_bytes() if not prefix and k==policy else blob(k))
 for k,name in [('tests','tests.txt'),('log','tcp.log')]:assert t[k]==sha((d/(prefix+name)).read_bytes())
 a=read(d/(prefix+'responses.json'))
 assert len(a)==len(packets)==80
 states=[x['state'] for x in a]
 old=states[1]['selected']
 new=states[61]['selected']
 left=states[5]['active'][1]
 assert len({old,new,left})==3 and old and new and left
 for n,(x,p) in enumerate(zip(a,packets),1):
  f=x['reply']
  s=x['state']
  assert s['last']==f['frame_id']==n and x['sha256']==p.split()[2].decode()
  assert f['status']=='OK' and (n==1 or s['now']>states[n-2]['now'])
  assert s['selected']==(old if 2<=n<10 else new if 62<=n<70 else None)
  assert s['simulatedDepth']==(old if 2<=n<30 else new if n>=62 else None)
  expected=[old if 2<=n<24 else new if n>=62 else None,left if n>=6 else None]+[None]*6
  if prefix and n in (13,73):expected[0]=None
  assert s['active']==expected,(n,s)
  if len(f['detections'])==3:
   assert sorted(f['detections'],key=lambda y:y['centerX'])[1]['instance_id'] not in s['active']
 assert states[-1]['drops']==(2 if prefix else 0)
 print(prefix or 'after',states[-1]['ticks'],states[-1]['drops'],min(x['freeRAMGiB'] for x in t['samples']))
for platform in ('Editor','Android'):
 m=read(d/(platform+'-Application')/'manifest.json')
 assert m['exitCode']==0 and sha((root/policy).read_bytes()) in [x['sha256'] for x in m['files']]
