from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/bridge-swipes-20261221')
old=d.parent/'scene-map-20261220'
rev='d6cc2b39612b29fc04d7471b259266c15694bd79'
git=lambda *args:subprocess.check_output(['git',*args])
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,shutil
v=int(sys.argv[1])
run=d.name+'-BridgeRoutes-v'+str(v)
lab=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
out=project/('.codex-tmp/park-bridge-route-checks-'+run)
log=d.parent/'park-bridge-routes-20261122'/run
base=d.parent/'android-palm-20261221'
subprocess.run([sys.executable,base/'verify_inputs.py',rev],check=True)
files=read(lab/'source-input.json')['payloadFiles']
assert len(files)==1860 and files[:-2]==read(base/'candidate-input.json')['payloadFiles']
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['routes.cs.txt','routes.meta.txt']]
assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+e for e in ['','.meta']]
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
stats=read(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
rows=[l.split('\t') for l in (out/'swipes.tsv').read_text().splitlines()]
effects=(out/'effects.txt').read_text().splitlines()
routes=(out/'routes.txt').read_text()
assert len(rows)==84 and len(effects)==12
for scenario in ['Tree','Bugs','Statue','Room','Plant','Pet']:
 assert 'Park'+scenario+': saved Bridge route' in routes
 for sign in ['1','-1']:
  group=[r for r in rows if r[:2]==[scenario,sign]]
  assert [r[2] for r in group]==['UI','loss','gap','far','vertical','hold','cast']
  assert all(r[3:]==['0','0'] for r in group[:-1])
  assert group[-1][3]=='1' and int(group[-1][4])>50 and 0<float(group[-1][5])<=.15
  assert sum(l.startswith('Park'+scenario+' pass='+('1' if sign=='1' else '2')+' observed=True ') for l in effects)==1
for p in out.iterdir():
 if p.suffix in ['.txt','.tsv','.png']:shutil.copyfile(p,d/p.name)
e=dict(source=rev,run=run,inputs=len(files),restored=len(before),maxSampleGap=max(float(r[5]) for r in rows if r[2]=='cast'),minFreeGiB=min(i['freeRAMGiB'] for i in stats['samples']),hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log',*out.glob('*.png'),*out.glob('*.txt'),out/'swipes.tsv']})
hci='eae26868f857a7607a9fa2973fe9bc88c0260740'
prefix='Assets/Scripts/MagicMR/'
sources={p:git('show',hci+':'+p) for p in ['README.md','Assets/Scenes/BridgeTest.unity',*[prefix+f for f in ('StudySpec.cs','GestureManager.cs','SwipeGestureDetector.cs','SwipeGestureDetector.cs.meta')]]}
assert b'1.5 m/s' in sources['README.md']
guid=sources[prefix+'SwipeGestureDetector.cs.meta'].split(b'guid: ')[1].split()[0]
component,=[c for c in sources['Assets/Scenes/BridgeTest.unity'].split(b'--- !u!') if guid in c]
for mark in [b'm_Enabled: 1',b'm_SwipeSpeedThreshold: 0.85',b'm_CooldownSeconds: 0.5',b'm_MinHorizontalRatio: 0.65']:assert mark in component
for mark in [b'SwipeSpeedThreshold = 0.85f',b'SwipeCooldownSeconds = 0.5f',b'SwipeMinHorizontalRatio = 0.65f',b'GlobalCooldownSeconds = 0.5f']:assert mark in sources[prefix+'StudySpec.cs']
for mark in [b'RightHandJoints',b'new Vector3(delta.x, 0f, delta.z)',b'GestureManager.Notify(EditDimension.Rule',b'm_SwipeSpeedThreshold = StudySpec.SwipeSpeedThreshold']:assert mark in sources[prefix+'SwipeGestureDetector.cs']
e['hci']=dict(source=hci,hashes={p:hashlib.sha256(b).hexdigest() for p,b in sources.items()})
(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())
print(e['maxSampleGap'],e['minFreeGiB'])
