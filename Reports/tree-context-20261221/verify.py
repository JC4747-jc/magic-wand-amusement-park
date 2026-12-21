from pathlib import Path as P
import hashlib,json,subprocess
d=P(__file__).parent
run='tree-baseline-context-20261221'
base='da732957cc27ac00374e6997d0159d0f12296d82'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
config=subprocess.check_output(['git','show',base+':object-detection-demo/scene_profiles.json'])
assert json.loads(config)['tree']['weights'] is None
plan=read(d/'plan.json')
r=read(d/'report.json')
res=read(d/'resources.json')
assert r['status']=='DIAGNOSTIC_COMPLETED' and r['plan_sha256']==sha(d/'plan.json')
assert r['protected_inputs_unchanged'] and not any(r[k] for k in ['training_started','production_activated','device_validated','independent_project_accuracy'])
assert res['runId']==run and res['exitCode']==0 and not res['guardStop'] and not res['trainingAttempted']
assert res['runnerSha256']==sha(P('Tools/tree_context.py'))==r['admission']['runner_sha256']
assert res['launcherSha256']==sha(P('Tools/tree_context_bounded.ps1'))
assert r['admission']['owned_job_attached'] and r['admission']['run_id']==run
for k,v in plan['protected_inputs'].items():assert sha(P(k))==v
m=read(P('Reports/six-ready-20261219/manifest.json'))
valid={u['key']:u for u in m['records'] if u['side']=='valid' and not u['key'].startswith('tree/')}
train={m['files'][u['path']] for u in m['records'] if u['side']=='train'}
rows=plan['diagnostic_images']
assert len(valid)==len(rows)==len(set(x['sha256'] for x in rows))==88
assert set(valid)=={x['image_id'] for x in rows}
for x in rows:
 k=valid[x['image_id']]['path']
 assert x['split']==k.split('/')[0] and x['source_path'].endswith('/'+k)
 assert sha(P(x['source_path']))==x['sha256']==m['files'][k]==r['input_hashes'][x['source_path']] and x['sha256'] not in train
assert len(plan['models'])==len(r['models'])==5
totals={}
shared={}
for u,v in zip(plan['models'],r['models']):
 name=u['name']
 assert v['name']==name and sha(P(u['path']))==u['sha256']==v['sha256']
 assert len(v['images'])==88 and v['relevant_names'][str(v['tree_class_id'])]=='Tree'
 counts={}
 for row,p in zip(rows,v['images']):
  key=row['image_id']
  assert p['image_id']==key and len(p['predictions'])<=8
  group=counts.setdefault(row['split'],dict(images=0,triggered=0))
  group['images']+=1
  for b in p['predictions']:
   x,y,X,Y=b['xyxy']
   assert .399<=b['confidence']<=1 and 0<=x<X<=row['size'][0] and 0<=y<Y<=row['size'][1]
  if any(b['confidence']>=.5 for b in p['predictions']):
   group['triggered']+=1
   shared.setdefault(key,[]).append(name)
 assert counts==v['totals_by_original_split']
 totals[name]=sum(o['triggered'] for o in counts.values())
review={k:v for k,v in shared.items() if len(v)>=3}
assert len(review)==5
out=dict(source=base,config=hashlib.sha256(config).hexdigest(),report=sha(d/'report.json'),resources=sha(d/'resources.json'),totals=totals,review=review,minFreeGiB=min(s['freeRAMGiB'] for s in res['samples']),toolHashes={k:sha(P('Tools')/k) for k in ['build_process_job.ps1','windows_statue_training_policy.py']})
(d/'checks.json').write_text(json.dumps(out,indent=2)+'\n')
print(totals,out['minFreeGiB'])