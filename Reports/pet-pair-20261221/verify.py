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
parent='a3fa0f98400c54e68e10ccf1a4f3d08b72b5904a'
prior=d.parent/'pet-box-20261221'
assert sha(prior/'checks.json')=='ce759c3facdca4b8e782d7cde71fb8597302d80cbad348e95ac9276b90a97deb'
baseline=prior/(prior.name+'-candidate')
assert sha(baseline/'rows.json')==read(prior/'checks.json')['runs']['candidate']['hashes']['rows.json']
report=dict(parent=parent,baseline=sha(baseline/'rows.json'),score=sha(Path('Tools/score_six_boxes.py')),runs={},results={})
def get(tag):
 folder=d/(d.name+'-'+tag)
 res=read(folder/'resources.json')
 inputs=read(folder/'inputs.json')
 files=inputs['files']
 assert not res['guards'] and inputs['cmd'][-3]=='640'
 revision='32482c23f773e49579f2d3f14c7e72ef03d7b859' if tag.startswith('raw') else parent
 for name,h in files.items():
  assert hashlib.sha256(subprocess.check_output(['git','show',revision+':object-detection-demo/'+name])).hexdigest()==h
 rows=read(folder/'rows.json')
 assert all(x['reply']['model_validation']=='DEV_ONLY' and x['reply']['weights_sha256']==inputs['inputs']['weight'] for x in rows)
 report['runs'][tag]=dict(hashes={p.name:sha(p) for p in folder.iterdir() if p.is_file()},weight=inputs['inputs']['weight'],minimumRam=min(x[1] for x in res['samples']),medianMs=statistics.median(x['elapsed'] for x in rows))
 latencies=sorted(row['elapsed'] for row in rows if row['source'] in mixed)
 if latencies:
  assert len(latencies)==27
  report['runs'][tag]['mixedMedianMs']=latencies[13]
  report['runs'][tag]['mixedP95Ms']=latencies[25]
 result={row['source']:boxes(row) for row in rows}
 assert len(result)==len(rows)
 return result
for model in ['default','prior','occlusion','candidate','11s']:
 raw='raw' if model=='default' else 'raw-'+model
 before=get(raw)
 after=get(model)
 assert set(before)==set(mixed)
 assert report['runs'][model]['weight']==report['runs'][raw]['weight']
 if model=='default':
  assert report['runs'][model]['weight']==read(baseline/'inputs.json')['files']['yolov8n.pt']
  after.update({r['source']:boxes(r) for r in read(baseline/'rows.json') if r['source'] in video})
 assert set(after)==set(truth)
 def tally(keys,pred):
  totals={c:dict(tp=0,fp=0,fn=0) for c in ['Cat','Dog']}
  for k in keys:
   result=score(list(totals),truth[k],pred[k])
   for c in totals:
    for key in totals[c]:totals[c][key]+=result[c][key]
  return totals
 result=dict(video=tally(video,after),mixed=tally(mixed,after),mixedBefore=tally(mixed,before),
             changed=[k for k in mixed if before[k]!=after[k]],
             twoDogs={k:tally([k],after)['Dog'] for k in double},
             farCats=tally([k for k in video if k.startswith(('cat026','cat053'))],after))
 neg=get('neg-'+model)
 assert len(negatives)==20 and set(neg)==set(negatives)
 assert report['runs'][model]['weight']==report['runs']['neg-'+model]['weight']
 result['falseTriggerImages']={negatives[k]:[label for label,c,b in v] for k,v in neg.items() if v}
 result['multiDogBefore']={k:tally([k],before)['Dog'] for k in double}
 assert result['multiDogBefore']==result['twoDogs']
 report['results'][model]=result
 print(model,result['video'],result['mixed'],result['changed'],[s['tp'] for s in result['twoDogs'].values()],result['farCats']['Cat'])
(d/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
