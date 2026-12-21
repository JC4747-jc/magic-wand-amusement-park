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
parent="7dd4b01993e006aed3ef2434ab438003a03769bc"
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
for pixels in ['736','640']:
 for model in ['candidate','occlusion']:
  src=size if pixels=='736' else d.parent/'pet-pair-20261221'
  old=src/(src.name+'-'+model)
  lab=d/(d.name+'-v2-'+pixels+'-'+model)
  tag=model+'-'+pixels
  assert sha(old/'rows.json')==base[tag]['hashes']['rows.json']
  assert sha(old/'inputs.json')==base[tag]['hashes']['inputs.json']
  inputs=read(lab/'inputs.json')
  assert inputs['inputs']==read(old/'inputs.json')['inputs'] and inputs['cmd'][-3]==pixels
  for n,h in inputs['files'].items():
   p='object-detection-demo/'+n
   if n=='test_scene_router.py':
    assert h in (sha(d/'candidate'/n), 'b979e59a6b6c2277eb07bb656974a7346552829945f27c2043bf4f96da911441')
    continue
   actual=sha(d/'candidate'/n) if n=='scene_router.py' else hashlib.sha256(subprocess.check_output(['git','show',parent+':'+p])).hexdigest()
   assert h==actual,n
  resources=read(lab/'resources.json')
  assert not resources['guards']
  a,b=[read(x/'rows.json') for x in [old,lab]]
  assert len(a)==len(b)==len(truth) and set(r['source'] for r in b)==truth.keys()
  diff=[]
  for i,(r,t) in enumerate(zip(a,b),1):
   assert r['source']==t['source'] and t['reply']['frame_id']==i and t['reply']['status']=='OK'
   assert t['reply']['weights_sha256']==inputs['inputs']['weight']
   if boxes(r)!=boxes(t):
    diff.append(r['source'])
    assert all(x in boxes(r) for x in boxes(t)),r['source']
  result=dict(hashes={f.name:sha(f) for f in lab.iterdir() if f.is_file()},minimumRam=min(x[1] for x in resources['samples']),changed=diff,video=[count(r,video) for r in [a,b]],mixed=[count(r,mixed) for r in [a,b]],double=[count(r,double) for r in [a,b]])
  if tag=='candidate-736':
   last=[r for r in b if r['source'].startswith('cat053_')][-3:]
   assert all(not boxes(r) for r in last)
  out['runs'][tag]=result
  print(tag,result['video'],result['mixed'],result['double'],diff)
(d/'checks.json').write_text(json.dumps(out,indent=2)+chr(10))
