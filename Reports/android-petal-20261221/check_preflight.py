from pathlib import Path
import json,hashlib
d=Path(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(d/'candidate-input.json')
p=Path('D:/MagicMRSourceCandidate/20261120')
files={x.relative_to(p).as_posix():sha(x) for folder in ['Assets','ProjectSettings','Packages'] for x in (p/folder).rglob('*') if x.is_file()}
assert len(files)==1840 and files==read(d/'before.json')
result=dict(source=m['gitHead'],restored=len(files),manifest=sha(d/'candidate-input.json'),runs=[])
for i in [1,3,6,7]:
 b=d/(d.name+'-r'+str(i))
 log=b/'build.log'
 meta=b/'build.log.resources.json'
 manifest=b/'source-input.json'
 r=read(meta)
 lines=log.read_text(errors='replace').splitlines()
 rows=read(manifest)['payloadFiles']
 assert len(rows)==len(m['payloadFiles'])==1858
 diff={}
 for x,y in zip(rows,m['payloadFiles']):
  assert x['path']==y['path']
  if x['sha256']!=y['sha256']:
   assert sha(d/(Path(x['path']).name+'.stage'))==x['sha256']
   diff[x['path']]=x['sha256']
 marks=['PARK_NATURAL_MODEL_CHECKS_PASS','PARK_SHARED_INTERACTION_REGRESSION_PASS','PROJECT_SCENE_AUDIT_PASS','STEREO_INTEGRATION_CHECKS_PASS','F2G_POSE_CHECKS_PASS','PASSTHROUGH_ROOM_PASS']
 if i==1:
  assert not diff and all(any(l.startswith(mark) for l in lines) for mark in marks)
 else:
  assert set(diff)=={'Assets/Editor/ResourceBoundedAndroidBuild.cs','Assets/Editor/AllScenesValidationBuild.cs'}
  assert sum(l.startswith('ANDROID_PREFLIGHT_REUSED: 758BC5A3E401') for l in lines)==2
 result['runs'].append(dict(run=b.name,editorChanges=diff,hashes={f.name:sha(f) for f in [log,meta,manifest,b/'build.ps1']},checks=[l for l in lines if l.startswith(tuple(marks))],**{k:r[k] for k in ['outcome','guardStop','minimumSampledFreeMemoryGiB','preparedDag']}))
(d/'preflight.json').write_text(json.dumps(result,indent=2)+'\n')
print(result['restored'],len(result['runs']))

