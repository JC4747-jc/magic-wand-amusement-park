from pathlib import Path
import sys, json, hashlib, statistics, subprocess
sys.path.insert(0,'Tools')
from score_six_boxes import score
d=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def boxes(row):
 return [(x['class'],x['confidence'],x['bbox']) for x in row['reply']['detections']]
truth={}
for n in ['pet-stereo-source-20261121/truth.json','pet-tile-20261121/holdout-truth.json']:
 for c in read(d.parent/n)['clips']:
  for f in c['frames']:
   truth[c['subject']+'_'+str(f['frameIndex'])]=[(c['species'],f['truth'])]
video=set(truth)
mixed={}
negatives={}
for r in read(d.parent/'pet-scope-20261218/audit.json')['records']:
 if not r['boxes']:negatives[r['key']]=r['index']
 if {x[0] for x in r['boxes']}=={'Cat','Dog'}:
  truth[r['key']]=[(x[0],x[1:]) for x in r['boxes']]
  mixed[r['key']]=r['split']
double=[k for k in mixed if sum(label=='Dog' for label,_ in truth[k])==2]
assert (len(video),len(mixed),len(double))==(60,27,2)
from score_six_boxes import iou
parent="c8021bf0f8a0cecf0dc3645ef623ae5ef69079d1"
size=d.parent/'pet-size-20261221'
assert sha(size/'checks.json')=='18f46f2fbb66bdc6ba2f61fe6b693ab7f9b2eb44e26f0d2a6e024209b051a3e7'
base=read(size/'checks.json')['runs']
out=dict(parent=parent,score=sha(Path("Tools/score_six_boxes.py")),runs={})
def count(rows,keys):
 total=[0,0,0]
 for r in rows:
  if r['source'] not in keys:continue
  for item in score(['Cat','Dog'],truth[r['source']],boxes(r)).values():
   for i,label in enumerate(['tp','fp','fn']):total[i]+=item[label]
 return total

def select(items,past,mode):
 strong=[b for b in items if b['confidence']>=.5]
 def clash(b):
  return any(x['class']!=b['class'] and iou(x['bbox'],b['bbox'])>=2/3 for x in strong)
 clean=[b for b in strong if not clash(b)]
 if mode=='raw':return strong,clean
 if mode=='reject':return clean,clean
 result=clean.copy()
 for b in strong:
  if b in clean:continue
  votes=[{x['class'] for x in frame if iou(x['bbox'],b['bbox'])>=.4} for frame in past]
  if len(votes)==2 and all(v=={b['class']} for v in votes):result.append(b)
 return result,clean

def run(rows,mode,reset=False):
 filtered=[]
 longest={}
 for r in rows:
  k=r['source']
  clip,idx=k.rsplit('_',1) if not reset else (k,0)
  t=r['reply']['timestamp']
  if reset or not filtered or session!=r['session'] or not 0<t-last<=650:
   past=[];streak={}
  session=r['session'];last=t
  raw=r['reply']['detections']
  items,clean=select(raw,past,mode)
  assert sorted(map(str,items))==sorted(map(str,select(raw[::-1],past,mode)[0]))
  past=(past+[clean])[-2:]
  streak={(x['class'],x['instance_id']):streak.get((x['class'],x['instance_id']),0)+1 for x in items}
  assert len(streak)==len(items)
  v=longest.setdefault(clip,dict(Cat=0,Dog=0))
  for (label,_),length in streak.items():v[label]=max(v[label],length)
  filtered.append(dict(source=k,reply=dict(detections=items)))
 if reset:return count(filtered,mixed)
 return dict(labeled=count(filtered,video),maxConsecutive=longest,
  opposite3=[c for c,v in longest.items() if v['Dog' if c.startswith('cat') else 'Cat']>=3],
  subject3=[c for c,v in longest.items() if v['Cat' if c.startswith('cat') else 'Dog']>=3])
out['truthInputs']={n:sha(d.parent/n) for n in ['pet-stereo-source-20261121/truth.json','pet-tile-20261121/holdout-truth.json','pet-scope-20261218/audit.json','pet-size-20261221/checks.json']}
for model in ['candidate','occlusion']:
 lab=d/(d.name+'-736-'+model)
 rows=read(lab/'rows.json')
 f=size/(size.name+'-'+model)/'rows.json'
 assert sha(f)==base[model+'-736']['hashes']['rows.json']
 photos=[r for r in read(f) if r['source'] in mixed]
 assert len(photos)==27 and len(rows)==210 and video<={r['source'] for r in rows}
 for j in range(10):
  batch=[r for r in rows if r['session']==j]
  assert [r['source'] for r in batch]==[batch[0]['source'][:-1]+str(i) for i in range(4,25)]
 inputs=read(lab/'inputs.json')['inputs']
 assert inputs.pop('weight')==rows[0]['reply']['weights_sha256']
 if model=='candidate':first=inputs
 else:assert first==inputs
 o=out['runs'][model]=dict(hashes={p.name:sha(p) for p in lab.iterdir()},photos=sha(f),weights=rows[0]['reply']['weights_sha256'],frames={r['source']:inputs[r['source']] for r in rows})
 for mode in ['raw','reject','history']:
  a=o[mode]=run(rows,mode)
  a['independentPhotos']=run(photos,mode,True)
  print(model,mode,a['labeled'],a['independentPhotos'],a['opposite3'],len(a['subject3']))
(d/'checks.json').write_text(json.dumps(out,indent=2))
