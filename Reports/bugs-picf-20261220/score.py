"""Score recorded TCP answers, then replay unchanged boxes on a controlled clock."""
from pathlib import Path
import json,hashlib,sys
here=Path(__file__).parent
a=json.loads((here/'results-r3.json').read_bytes())
assert a['nativeExit']==0 and not a['guardStops'] and len(a['rows'])==31
for i in (17,24):
 block=a['rows'][i:i+7]
 assert [r['phase'] for r in block]==['lock','repeat','loss','shortReturn','away','expiry','reacquire']
 assert all(not block[j]['detections'] for j in (2,4,5))
 ids=[block[j]['detections'][0]['instance_id'] for j in (0,1,3,6)]
 assert ids[0]==ids[1]==ids[2]!=ids[3]
 print(block[0]['image'],[round(block[y]['receivedSec']-block[x]['receivedSec'],3) for x,y in [(1,3),(3,6)]])
stage=Path('D:/MagicMRSourceCandidate/plant-main-live-20261218')
for name,digest in a['inputs'].items():
 assert hashlib.sha256((stage/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(stage))
from scene_router import InstanceTracker,PARK_TRACK_REACQUIRE_SECONDS as ttl
assert ttl==1.5
rows=a['rows']
assert rows[0]['status'].startswith('SCENE_NOT_CONFIGURED') and not rows[0]['detections']
dev=[r for r in rows if r['phase']=='dev']
assert len(dev)==16 and len({r['sha256'] for r in dev})==16
classes=['Cockroach','Spider']
counts={c:dict(tp=0,fp=0,fn=0) for c in classes}
examples={}
def iou(b,t):
 x,y,u,v=b
 l,h,r,k=t
 cross=max(0,min(u,r)-max(x,l))*max(0,min(v,k)-max(y,h))
 return cross/((u-x)*(v-y)+(r-l)*(k-h)-cross)
for row in dev:
 gt=[]
 for line in row['labels']:
  c,x,y,w,h=map(float,line.split())
  gt.append((classes[int(c)],[(x-w/2)*row['width'],(y-h/2)*row['height'],(x+w/2)*row['width'],(y+h/2)*row['height']]))
 for det in sorted(row['detections'],key=lambda t:-t['confidence']):
  c=det['class']
  score,index=max(((iou(det['bbox'],box),j) for j,(name,box) in enumerate(gt) if name==c),default=(0,None))
  if score>=.5:
   counts[c]['tp']+=1
   gt.pop(index)
   examples.setdefault(c,det)
  else:
   counts[c]['fp']+=1
   print('FP',row['image'],c)
 for c,_ in gt:
  counts[c]['fn']+=1
  print('FN',row['image'],c)
print(counts)
assert set(examples)==set(classes)
for c,d in examples.items():
 for gap in (.85,1.499,1.5,1.501,1.8):
  t=InstanceTracker(ttl=ttl)
  start=t.assign([dict(d)],1,0)[0]['instance_id']
  assert t.assign([],2,.1)==[]
  end=t.assign([dict(d)],3,gap)[0]['instance_id']
  assert (start==end)==(gap<=ttl)
 print(c,'controlled TTL replay passed')
print('TCP',len(rows),a['nativeExit'],min(x['freeRAMGiB'] for x in a['samples']))
