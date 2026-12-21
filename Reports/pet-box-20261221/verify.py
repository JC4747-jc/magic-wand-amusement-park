from pathlib import Path
import json,hashlib,statistics,subprocess
d=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def iou(a,b):
 x,y,r,t=a
 l,v,w,h=b
 common=max(0,min(r,w)-max(x,l))*max(0,min(t,h)-max(y,v))
 return common/((r-x)*(t-y)+(w-l)*(h-v)-common)
def boxes(row):return [(x['class'],x['confidence'],x['bbox']) for x in row['reply']['detections']]
truth={}
for source in ['pet-stereo-source-20261121/truth.json','pet-tile-20261121/holdout-truth.json']:
 for clip in read(d.parent/source)['clips']:
  for f in clip['frames']:
   truth[clip['subject']+'_'+str(f['frameIndex'])]=(clip['species'],f['truth'])
assert len(truth)==60
parent='32482c23f773e49579f2d3f14c7e72ef03d7b859'
original=read(d.parent/'scene-switch-20261221/scene-switch-20261221-r4/rows.json')
prior={x['source']:boxes(x) for x in original if x['session']==0 and '-' in x['source']}
assert len(prior)==18
data={}
for name in ('base640','base416','base512','base768','candidate'):
 root=d/(d.name+'-'+name)
 evidence=read(root/'inputs.json')
 for path,digest in evidence['files'].items():
  p=Path('object-detection-demo')/path
  if name=='candidate' and path=='scene_router.py':assert sha(p)==digest
  else:assert hashlib.sha256(subprocess.check_output(['git','show',parent+':'+p.as_posix()])).hexdigest()==digest
 rows=read(root/'rows.json')
 assert len(rows)==78 and {r['source'] for r in rows}==set(truth)|set(prior)
 if name=='base640':
  baseline={row['source']:boxes(row) for row in rows}
  assert all(baseline[k]==v for k,v in prior.items())
 if name=='candidate':
  changes={row['source']:boxes(row) for row in rows if boxes(row)!=baseline[row['source']]}
  key='dog023_04-14'
  assert list(changes)==[key] and len(baseline[key])==2 and changes[key]==baseline[key][:1]
 score={label:dict(match=0,wrong=0,miss=0) for label in ('Cat','Dog')}
 for row in rows:
  k=row['source']
  if k not in truth:continue
  label,target=truth[k]
  hits=[c for c,_,b in boxes(row) if iou(target,b)>=.50]
  score[label]['match' if label in hits else 'wrong' if hits else 'miss']+=1
 res=read(root/'resources.json')
 assert not res['guards']
 data[name]=dict(metrics=score,medianMs=statistics.median(r['elapsed'] for r in rows),minimumRam=min(v[1] for v in res['samples']),hashes={p.name:sha(p) for p in root.iterdir() if p.is_file()})
 print(name,score,data[name]['medianMs'])
assert data['candidate']['metrics']==data['base640']['metrics']
test=d/'tests.txt'
assert 'Ran 22 tests' in test.read_text() and test.read_text().strip().endswith('OK')
out=dict(parent=parent,runs=data,priorAudit=sha(d.parent/'scene-switch-20261221/audit.json'),dogBefore=baseline[key],dogAfter=changes[key],tests=sha(test))
(d/'checks.json').write_text(json.dumps(out,indent=2)+'\n')
