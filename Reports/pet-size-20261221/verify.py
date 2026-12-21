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
old=d.parent/'pet-pair-20261221'
assert sha(old/'checks.json')=='bcab81738cd86e90dc9fa805d41f221a7c4e67b66ea9704b9c74758b2460eed7'
prior=read(old/'checks.json')
assert sha(Path('Tools/score_six_boxes.py'))==prior['score']
parent="59d021776d47e681b29fa3a763e9fb70a4aa6fdf"
out=dict(parent=parent,baseline=sha(old/'checks.json'),runs={})
def load(folder,tag):
 lab=folder/(folder.name+'-'+tag)
 hashes={n:sha(lab/n) for n in prior['runs'][tag]['hashes']}
 if folder==old:assert hashes==prior['runs'][tag]['hashes']
 inp=read(lab/'inputs.json')
 resources=read(lab/'resources.json')
 assert not resources['guards']
 assert inp['cmd'][-3]==('640' if folder==old else '736')
 assert inp['inputs']==read(old/(old.name+'-'+tag)/'inputs.json')['inputs']
 if folder!=old:
  for name,h in inp['files'].items():
   assert hashlib.sha256(subprocess.check_output(['git','show',parent+':object-detection-demo/'+name])).hexdigest()==h
 rows=read(lab/'rows.json')
 assert all(r['reply']['weights_sha256']==inp['inputs']['weight'] and r['reply']['status']=='OK' and r['reply']['frame_id']==i for i,r in enumerate(rows,1))
 assert len(rows)==len({r['source'] for r in rows})
 return rows,hashes,min(x[1] for x in resources['samples'])
def tally(keys,pred):
 totals={c:dict(tp=0,fp=0,fn=0) for c in ['Cat','Dog']}
 for k in keys:
  result=score(list(totals),truth[k],boxes(pred[k]))
  for c in totals:
   for key in totals[c]:totals[c][key]+=result[c][key]
 return totals
import re
proto={}
def source(file):
 return subprocess.check_output(['git','show',parent+':object-detection-demo/'+file])
exec(source('scene_protocol.py'),proto)
ttl=float(re.search(rb'PARK_TRACK_REACQUIRE_SECONDS = ([0-9.]+)',source('scene_router.py'))[1])
def isolated(pred):
 sequences={}
 for k in pred:
  if k not in video:continue
  name=k.split('_')[0]
  if name not in sequences:
   tracker=proto['InstanceTracker'](ttl=ttl)
   sequences[name]=[]
  row=pred[k]['reply']
  hits=tracker.assign([dict(x) for x in row['detections']],row['frame_id'],row['timestamp']/1000)
  label,box=truth[k][0]
  valid=[x for x in hits if x['class']==label and iou(x['bbox'],box)>=.5]
  sequences[name].append(max(valid,key=lambda x:x['confidence'])['instance_id'].split(':')[-1] if valid else None)
 return sequences
for tag in ['occlusion' ,'candidate']:
 for folder in (old,d):
  rows,h,ram=load(folder,tag)
  neg,nh,nram=load(folder,'neg-'+tag)
  pred={r['source']:r for r in rows}
  assert pred.keys()==truth.keys() and {r['source'] for r in neg}==negatives.keys()
  if folder==old:order=list(pred)
  else:assert order==list(pred)
  tracks={}
  for k in order:
   if k not in video:continue
   species,box=truth[k][0]
   valid=[x for x in pred[k]['reply']['detections'] if x['class']==species and iou(x['bbox'],box)>=.5]
   tracks.setdefault(k.split('_')[0],[]).append(max(valid,key=lambda x:x['confidence'])['instance_id'] if valid else None)
  assert len(tracks)==10 and all(len(t)==6 for t in tracks.values())
  complete=[name for name,t in tracks.items() if all(t) and len(set(t))==1]
  times=sorted(x['elapsed'] for x in rows if x['source'] in mixed)
  res=dict(hashes=h,negativeHashes=nh,minFreeGiB=min(ram,nram),video=tally(video,pred),mixed=tally(mixed,pred),tracks=tracks,complete=complete,negative=[x['source'] for x in neg if boxes(x)],mixedMs=[times[13],times[25]],farCats=tally([k for k in video if k.startswith(('cat026','cat053'))],pred)['Cat'])
  if folder==old:
   for name in ('video','mixed'):assert res[name]==prior['results'][tag][name]
  seq=isolated(pred)
  assert all([bool(i) for i in seq[k]]==[bool(i) for i in tracks[k]] for k in seq)
  res['isolated']=seq
  res['stable']=[k for k,v in seq.items() if all(v) and len(set(v))==1]
  res['switches']=sum(bool(a and b and a!=b) for v in seq.values() for a,b in zip(v,v[1:]))
  print('isolated',res['stable'],res['switches'])
  out['runs'][tag+('-640' if folder==old else '-736')]=res
  print(tag,folder.name,res['video'],res['mixed'],len(res['negative']),res['mixedMs'],complete,res['farCats']['tp'])
(d/'checks.json').write_text(json.dumps(out,indent=2)+chr(10))
