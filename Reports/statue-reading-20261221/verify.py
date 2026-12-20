from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/statue-reading-20261221')
old=d.parent/'scene-map-20261220'
rev='e0b2423fe16be8ed7e8d10b2cba30e835ed213f7'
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
src=read(base/'candidate-input.json')['payloadFiles']
code='Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs'
editor='Assets/Editor/HciStatueNarrativeChecks.cs'
assert {r['path']:r['sha256'] for r in files[:-2] if r not in src}=={k:sha(P(k)) for k in (editor,code)}
assert len(files)==1860 and [r['path'] for r in files[:-2]]==[r['path'] for r in src]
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
import csv,re
from PIL import Image
import numpy as np
label=d.name+'-r3'
native=project/'.codex-tmp'/('hci-statue-narrative-'+label)
nativeLog=d.parent/'statue-effect-review-20261120'/label
r=read(nativeLog/'resources.json')
assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(d/label/'source-input.json')
assert read(d/label/'source-input.json')['payloadFiles']==files[:-2]
assert (native/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
gaps={}
for row in csv.DictReader((native/'layout.csv').open()):
 def mask(k):
  img=np.asarray(Image.open(native/(row['species']+'-mask-'+row['view']+'-'+k+'.png')).convert('RGB'))
  return np.where(img.sum(2)>12)
 y,x=mask('panel')
 assert min(x.min(),y.min())>3 and max(x.max(),y.max())<796
 gap=int(x.min()-mask('body')[1].max())
 assert gap==int(row['gapPixels']) and gap>=2
 gaps[row['species']+'-'+row['view']]=gap
assert len(gaps)==8
for item in ['layout.csv','result.txt']:shutil.copyfile(native/item,d/('native-'+item))
e['native']=dict(gaps=gaps,minFreeGiB=min(i['freeRAMGiB'] for i in r['samples']),sources={p.name:sha(p) for p in [nativeLog/'resources.json',nativeLog/'unity.log',d/label/'source-input.json',*native.glob('*.png')]})
before=d.parent/'bridge-swipes-20261221/ParkStatue.png'
assert sha(before)==read(before.parent/'evidence.json')['hashes']['ParkStatue.png']
def measure(p):
 rgb=np.asarray(Image.open(p).convert('RGB'),dtype=int)
 assert rgb.shape==(432,768,3)
 a,b,c=rgb.transpose(2,0,1)
 y,x=np.where((a>80)&(a<210)&(b>65)&(c>35)&(a>b)&(b>c)&(np.arange(768)>395))
 # Select the row and column runs filled by the broad, warm paper surface.
 yy=np.where(np.bincount(y)>65)[0]
 xx=np.where(np.bincount(x[np.isin(y,yy)])>len(yy)*.60)[0]
 xx=max(np.split(xx,np.flatnonzero(np.diff(xx)>1)+1),key=len)
 return [int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
e['paper']=[measure(before),measure(out/'ParkStatue.png')]
print(e['paper'])
b,n=e['paper']
assert n[2]-n[0]>1.8*(b[2]-b[0]) and n[1]>5 and n[3]<175
assert float(re.search(r'width=([\d.]+)',(out/'layout.txt').read_text())[1])>200
e['sourceSha256']=sha(P(code))
e['editorSha256']=sha(P(editor))
for species in ('Statue','BronzeBeast'):
 item=species+'-04-next-chapter.png'
 shutil.copyfile(native/item,d/item)

(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())
print(e['maxSampleGap'],e['minFreeGiB'])
