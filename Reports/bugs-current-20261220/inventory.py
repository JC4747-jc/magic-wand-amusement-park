from pathlib import Path as P
from collections import Counter
import json,subprocess,hashlib,datetime
d=P(__file__).parent
base='8359a0cb7c700a0d6f91b6804fae9cb6758c33b2'
def git(*args):return subprocess.check_output(['git',*args],timeout=40)
heads={ref.removeprefix('refs/heads/'):oid for oid,ref in [line.split() for line in git('ls-remote','--heads','origin').decode().splitlines()]}
def category(k):
 ext=P(k).suffix.lower()
 if ext=='.unity':return 'scene'
 if ext in ['.fbx','.glb','.gltf','.obj','.blend','.dae'] or k.endswith('.mesh.asset'):return 'model'
 if ext in ['.anim','.controller','.overridecontroller','.mask','.playable']:return 'animation'
 if ext in ['.cs','.py','.compute','.shader','.hlsl','.cpp','.java']:return 'code'
 if ext in ['.onnx','.pt','.tflite','.engine']:return 'weights'
 if ext=='.meta':return 'meta'
 return 'other'
report={}
for name,head in heads.items():
 rows=git('diff','--no-renames','--name-status','-z',base,head,'--','Assets','Packages','ProjectSettings','object-detection-demo')
 parts=rows.decode().strip('\0').split('\0')
 counts=Counter();scenes={}
 for status,k in zip(parts[::2],parts[1::2]):
  c=category(k);counts[c+'/'+status]+=1
  if k.startswith('Assets/Scenes/') and c=='scene':scenes[k]=status
 report[name]=dict(head=head,delta=dict(counts),diffSha256=hashlib.sha256(rows).hexdigest(),sceneChanges=scenes)
 print(name,head[:8],sum(counts.values()),len(scenes))
apk=json.loads((d.parent/'android-lake-20261220/acceptance.json').read_bytes())
plan=P('BRANCH_SCENE_PLAN.md').read_text(encoding='utf-8-sig').split('以下 14 个项目场景来自上述分支并集')[1].splitlines()
required=[l.split('|')[1].strip() for l in plan if l.startswith('| ')][2:16]
assert len(required)==len(set(required))==14
unpacked=[P(s).stem for s in apk['scenes']]
assert set(required)<=set(unpacked) and set(unpacked)-set(required)=={'ForestBlockout'}
for path in apk['scenes']:
 assert git('rev-parse',heads['mr/jc']+':'+path)==git('rev-parse',apk['source']+':'+path)
(d/'inventory.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),base=base,heads=report,apk=apk['sha256'],required=required,extra=['ForestBlockout']),indent=2)+'\n')
