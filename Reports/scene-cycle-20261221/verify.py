from pathlib import Path
import json,hashlib,collections,subprocess,sys
d=Path(__file__).resolve().parent
project=Path("D:/MagicMRSourceCandidate/20261120")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
base=d.parent/'android-awake-20261221'
source="c4c26584c3e91a42588405a5960a0be4241b8894"
build=read(base/'candidate-input.json')
assert not subprocess.check_output(['git','diff','--name-only',build['gitHead'],source,'--','Assets','Packages','ProjectSettings'])
before=read(base/'before.json')
assert len(before)==1840 and before=={x.relative_to(project).as_posix():sha(x) for a in ['Assets','Packages','ProjectSettings'] for x in (project/a).rglob('*') if x.is_file()}
inventory=read(d.parent/'bug-clearance-20261221/scenes.json')
expected={Path(i['scene']).stem for i in inventory['scenes']}
assert len(expected)==14
e=dict(source=source,restored=len(before),runs={})
for v in ['v1',sys.argv[1]]:
 name=d.name+'-'+v
 out=project/'.codex-tmp'/('scene-cycle-'+name)
 log=d/'logs'/name
 resources=read(log/'resources.json')
 assert resources['passed'] and not resources['guardStop'] and resources['exitCode']==0
 raw=read(d/name/'source-input.json')['payloadFiles']
 assert len(raw)==len(build['payloadFiles'])==1858
 changes={a['path']:a['sha256'] for a,b in zip(raw,build['payloadFiles']) if a!=b}
 assert all(a['path']==b['path'] for a,b in zip(raw,build['payloadFiles']))
 probe='Assets/Editor/LegacySceneStartupProbe.cs'
 assert set(changes)==({probe} if v=='v1' else {probe,'Assets/Scenes/BridgeStereoFusion.unity','Assets/Editor/BridgeStereoBuild.cs'})
 if v!='v1':
  for k,h in changes.items():assert sha(d/'Replay.cs.txt' if k==probe else Path(k))==h
 rows=[s.split('\t') for s in (out/'cycle.tsv').read_text().splitlines()]
 assert len(rows)==29 and len(set(r[1] for r in rows))==29
 summary=[]
 for i,(label,handle,roots,nodes,prior,alive,logger,unloaded,frames) in enumerate(rows):
  s=read(out/(label+'.json'))
  scene=label[3:]
  assert label[:2]==f'{i:02d}' and s['scene']==label and scene in expected
  assert int(prior)==(int(rows[i-1][3]) if i else 0) and alive=='0' and unloaded=='True' and int(frames)>=12
  assert int(logger)==int(i>=5) and s['activeCameras']==1 and s['errors']==0
  assert s['componentTypes'].count('MagicMR.DataLogger [MagicMR] enabled=True active=True')==int(logger)
  if i>=14:
   prev=read(out/(rows[i%14][0]+'.json'))
   assert scene==prev['scene'][3:]
   for key in ['cameras','componentTypes','activeParkActors','parkScenario','activeRealityEditors','changedPixels']:
    def clean(x):return sorted(k for k in x if not k.startswith('MagicMR.DataLogger ')) if isinstance(x,list) else x
    assert clean(s[key])==clean(prev[key]),(i,key)
  summary.append(dict(scene=scene,objects=int(nodes),priorDestroyed=int(prior),logger=int(logger),camera=s['activeCameras'],pixels=s['changedPixels'],json=sha(out/(label+'.json')),png=sha(out/s['snapshot'])))
 assert set(x['scene'] for x in summary)==expected and summary[-1]['scene']=='BridgeStereoFusion'
 warnings=collections.Counter(m.split('.')[0] for m in s['warningMessages'])
 assert len(s['warningMessages'])==s['warnings'] and all(m.startswith(('[Bridge] Connect failed:', 'No active UnityEngine.XR.')) for m in s['warningMessages'])
 e['runs'][v]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in resources['samples']),warnings=warnings,errors=s['errors'],changes=changes,entries=summary,hashes={p.name:sha(p) for p in [log/'unity.log',log/'resources.json',out/'cycle.tsv',out/'result.txt',d/name/'source-input.json']})
 print(v,warnings,sum(x['priorDestroyed'] for x in summary))
 (d/(v+'-bridge.png')).write_bytes((out/'00-BridgeStereoFusion.png').read_bytes())
panels=(out/'panels.txt').read_text().splitlines()
assert len(panels)==12 and all(x.endswith('overlap=False') for x in panels)
for f in ('cycle.tsv','panels.txt','result.txt'):(d/f).write_bytes((out/f).read_bytes())
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
