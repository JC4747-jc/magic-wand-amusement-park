"""Synthetic policy checks and isolated replay of stored real detector results."""
from pathlib import Path
import subprocess,hashlib,json
from itertools import product
parent="3398644d2609f9545ca96e024a6f0312baf35c13"
d=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
source='object-detection-demo/scene_protocol.py'
old=subprocess.check_output(['git','show',parent+':'+source])
new=Path(source).read_bytes()
def tracker(src):
 ns={}
 exec(src,ns)
 return ns['InstanceTracker'](ttl=1.5)
def step(t,i,xs,label='Dog'):
 boxes=[dict(x1=x,x2=x+100,y1=0,y2=100,**{'class':label}) for x in xs]
 return [x['instance_id'].split(':')[-1] for x in t.assign(boxes,i,i*.12)]
def run(src,label,rev,back):
 t=tracker(src)
 start=step(t,0,[100,180,400][::rev],label)
 mid=step(t,1,[140,400],label)
 end=step(t,2,[210,70,400][::back],label)
 assert start[::rev][-1]==mid[-1]==end[::back][-1]
 return [start,mid,end],set(start[::rev][:2])&set(end[::back][:2])
for name,a,b in product(['Cat','Dog'],[1,-1],[1,-1]):
 assert run(old,name,a,b)[1] and not run(new,name,a,b)[1]
 t=tracker(new)
 initial=step(t,0,[100],name)
 step(t,1,[],name)
 assert step(t,2,[105],name)==initial
 assert step(t,16,[105],name)!=initial
 t=tracker(new)
 initial=step(t,0,[140],name)
 assert not set(initial)&set(step(t,1,[100,180],name))
 assert step(t,2,[140],name)!=initial
 t=tracker(new)
 initial=step(t,0,[100,180],name)
 assert step(t,1,[100,140],name)[0]==initial[0]
 assert initial[1] not in step(t,2,[210],name)
assert run(old,'Tree',1,1)==run(new,'Tree',1,1)
report=dict(parent=parent,before=sha(old),after=sha(new),syntheticBefore=run(old,'Dog',1,1)[0],syntheticAfter=run(new,'Dog',1,1)[0],clips={})
def replay(src,rows):
 t=tracker(src)
 result=[]
 for r in rows:
  f=r['reply']
  hits=t.assign([dict(x) for x in f['detections']],f['frame_id'],f['timestamp']/1000)
  result.append([x['instance_id'].split(':')[-1] for x in hits])
 return result
for name in ['pet-size-20261221','pet-pair-20261221']:
 folder=d.parent/name
 for model in ['occlusion','candidate']:
  path=folder/(name+'-'+model)/'rows.json'
  h=sha(path.read_bytes())
  assert h==read(d.parent/'pet-size-20261221/checks.json')['runs'][model+('-736' if 'size' in name else '-640')]['hashes']['rows.json']
  rows=read(path)[:60]
  clips={}
  for r in rows:clips.setdefault(r['source'].split('_')[0],[]).append(r)
  assert len(clips)==10 and all(len(v)==6 for v in clips.values())
  changes={k:[replay(old,v),replay(new,v)] for k,v in clips.items() if replay(old,v)!=replay(new,v)}
  report['clips'][name+model]=dict(sha=h,changed=changes)
  print(name,model,list(changes))
(d/'cross.json').write_text(json.dumps(report,indent=2)+'\n')

