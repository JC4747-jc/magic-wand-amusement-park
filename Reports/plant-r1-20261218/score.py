import json,hashlib
from pathlib import Path
def read(name,h):
 b=Path('Reports/'+name+'-20261218/'+('queue' if name=='six-review' else 'comparison')+'.json').read_bytes()
 assert hashlib.sha256(b).hexdigest()==h
 return json.loads(b)
q={r['key']:r for r in read('six-review','596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722')['queue'] if r['profile']=='plant' and r['split']=='valid'}
dev=read('confusers','d0f2fbae30293e281023348ebbca505aaeef43c3407da827e8df13e9354983f4')['profiles']['plant']
def iou(a,b):
 area=lambda r:(r[2]-r[0])*(r[3]-r[1])
 inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
 return inter/(area(a)+area(b)-inter)
out=Path('.codex-tmp/plant-r1')
records=json.loads((out/'records.json').read_bytes())
assert len(records)==50 and len(q)==11 and len(set(r['imageSHA256'] for r in records))==50
scores={m:dict(tp=0,fp=0,fn=0,shortBelow48=[0,0],other=[0,0]) for m in ['baseline',*dev]}
for r in records:
 if '/valid/' not in r['image']: continue
 key='plant/'+Path(r['image']).stem
 v=q.pop(key)
 assert v['label']==r['labelSHA256'] and v['image']==r['imageSHA256'] and v['size']==r['size']
 gt=[b for name,b in v['gt']]
 assert [[round(x) for x in b] for b in gt]==r['boxes']
 assert r['short640']==[round(min(b[2]-b[0],b[3]-b[1])*640/max(r['size']),2) for b in gt]
 r['results']={}
 for m,s in scores.items():
  f=v if m=='baseline' else dev[m]['frames'][key]
  assert f['image']==v['image'] and f['gt']==v['gt']
  pred=f['pred'] if m=='baseline' else f['detections']
  misses=set(range(len(gt)))
  extras=[]
  for name,conf,b in sorted(pred,key=lambda x:-x[1]):
   assert name=='PottedPlant'
   score,i=max(((iou(b,gt[j]),j) for j in misses),default=(0,None))
   if score>=.5:misses.remove(i)
   else:extras.append([round(x) for x in b])
  counts=dict(tp=len(gt)-len(misses),fp=len(extras),fn=len(misses))
  assert all((f if m=='baseline' else f['counts']['PottedPlant'])[k]==counts[k] for k in ('fp','fn'))
  for k,n in counts.items():s[k]+=n
  for j,size in enumerate(r['short640']):s['shortBelow48' if size<48 else 'other'][int(j in misses)]+=1
  r['results'][m]=dict(missed=sorted(misses),extra=extras)
assert not q
train=[r for r in records if '/train/' in r['image']]
small={r['index']:sum(x<48 for x in r['short640']) for r in train if any(x<48 for x in r['short640'])}
assert len(train)==39 and sum(len(r['boxes']) for r in train)==56
print(scores,small)
for r in records:
 if 'results' in r:print(r['index'],r['short640'],[v['missed'] for v in r['results'].values()],r['results']['baseline']['extra'])
(out/'evidence.json').write_bytes(json.dumps(dict(independentReview=False,records=records,scores=scores),indent=2).encode()+b'\n')
