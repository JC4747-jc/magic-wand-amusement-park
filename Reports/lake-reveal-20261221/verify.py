from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/lake-reveal-20261221')
old=d.parent/'scene-map-20261220'
rev='0ef4f4740f4402af7b2b747599c48c74935dded7'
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

files=read(lab/'source-input.json')['payloadFiles']
src=read(base/'candidate-input.json')['payloadFiles']
code='Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs'
editor='Assets/Editor/HciStatueNarrativeChecks.cs'
lake=['Assets/Scripts/MagicMR/'+f+'.cs' for f in ('RoomMagicVisual','RoomWindowLandscape','RoomPhotoTransfer')]
assert {r['path']:r['sha256'] for r in files[:-2] if r not in src}=={k:sha(P(k)) for k in (editor,code,*lake,'Assets/Scripts/MagicMR/TabletopGestureRules.cs')}
rules='Assets/Scripts/MagicMR/TabletopGestureRules.cs'
# Check every unchanged build input against the published parent.
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for item in files[:-2]:
  k=item['path']
  if k in lake:continue
  proc.stdin.write((rev+':'+k+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==item['sha256'], k
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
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

expected={'slow':(0,-1),'fast':(1,1),'tilt64':(0,-1),'tilt66':(1,1),'depth':(1,1),'jump':(0,-1),'early':(1,1),'exact':(2,1.5),'late':(2,1.515625)}
bounds=[line.split() for line in (out/'boundary.tsv').read_text().splitlines()]
assert len(bounds)==18 and {(int(sign),test):(int(n),float(t)) for sign,test,n,t in bounds}=={(sign,k):val for sign in [-1,1] for k,val in expected.items()}
mixed=[line.split() for line in (out/'mixed.tsv').read_text().splitlines()]
assert mixed==[[a,str(t),b if t>=.5 else 'None'] for a,b in [('Appearance','Rule'),('Rule','Appearance')] for t in [.484375,.5,.515625]]
for p in [out/'boundary.tsv',out/'mixed.tsv',P(rules)]:e['hashes'][p.name]=sha(p)
from PIL import Image
import numpy as np
for p in [out/'wall.tsv',out/'progress.txt',*map(P,lake)]:e['hashes'][p.name]=sha(p)
assert np.allclose(np.loadtxt(out/'wall.tsv'),[[w,w,.0145] for w in [.2,.7,1.2]],atol=.0001)
levels=np.loadtxt(out/'progress.txt')
assert len(levels)==3 and all(a<=v<a+.2 for a,v in zip([.12,.46,.78],levels))
def blue(p):
 im=np.asarray(Image.open(p),dtype=int)
 assert im.shape[:2]==(432,768)
 r,g,b=im[:,:,:3].transpose(2,0,1)
 y,x=np.nonzero((b>r+35)&(b>g+12)&(b>100)&(np.arange(768)[None,:]>=317)&(np.arange(768)[None,:]<=490))
 return [int(v) for v in (x.min(),y.min(),x.max(),y.max(),len(x))]
prev=d.parent/'swipe-boundary-20261221'/'ParkRoom.png'
assert git('show',rev+':'+prev.as_posix())==prev.read_bytes()
e['bluePixels']={p.name:blue(p) for p in [out/('lake%d.png'%i) for i in range(3)]+[out/'ParkRoom.png']}
e['previous']=blue(prev)
print(e['bluePixels'],e['previous'])
assert e['bluePixels']['ParkRoom.png'][-1]>3*e['previous'][-1]
native=d.name+'-RoomMagic-v3'
magic=project/('.codex-tmp/hci-room-magic-'+native)
nativeLog=d.parent/'room-effect-review-20261120'/native
receipt=d/native/'source-input.json'
test=P('Assets/Editor/HciRoomMagicChecks.cs')
expectedFiles=files[:-2]
assert sum(i['path']==test.as_posix() for i in expectedFiles)==1
for item in expectedFiles:
 if item['path']==test.as_posix():item['sha256']=sha(test)
assert read(receipt)['payloadFiles']==expectedFiles
failed=project/('.codex-tmp/hci-room-magic-'+d.name+'-RoomMagic-v2/result.txt')
assert 'Room recognition differs from lighter' in failed.read_text()
e['failedV2']=sha(failed)
e['editorTest']=sha(test)
shutil.copyfile(failed,d/'failed-v2.txt')
stats2=read(nativeLog/'resources.json')
assert stats2['passed'] and not stats2['guardStop'] and stats2['sourceMetadataSha256'].lower()==sha(receipt)
assert (magic/'result.txt').read_text().startswith('PASS: saved ParkRoom;')
for item in ['motion-samples.txt','result.txt','gesture-timing.txt']:shutil.copyfile(magic/item,d/('room-'+item))
e['room']=dict(inputs=len(files)-2,run=native,minFreeGiB=min(i['freeRAMGiB'] for i in stats2['samples']),hashes={p.name:sha(p) for p in [receipt,nativeLog/'resources.json',nativeLog/'unity.log',*magic.glob('*.png'),*magic.glob('*.txt')]})
(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())
print(e['maxSampleGap'],e['minFreeGiB'])
