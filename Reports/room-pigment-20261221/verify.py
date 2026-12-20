from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/room-pigment-20261221')
old=d.parent/'scene-map-20261220'
rev='d021894b8672599d10e91f09378574b1a186ceff'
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
base=d.parent/'android-touch-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1860 and len(set(x['path'] for x in files))==1860
assert [x['path'] for x,y in zip(expected,read(base/'candidate-input.json')['payloadFiles'],strict=True) if x!=y]==['Assets/Resources/MagicMR/RoomPassthroughStyle.shader', 'Assets/Scripts/MagicMR/RoomMagicVisual.cs', 'Assets/Scripts/MagicMR/TabletopGestureRules.cs']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
  if x["path"] in ['Assets/Scripts/MagicMR/RoomMagicVisual.cs', 'Assets/Resources/MagicMR/RoomPassthroughStyle.shader']:
   assert x["sha256"]==sha(P(x["path"]))
   continue
  proc.stdin.write((rev+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['routes.cs.txt','routes.meta.txt']]
assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+e for e in ['','.meta']]
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
stats=read(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
rows=[l.split('\t') for l in (out/'casts.tsv').read_text().splitlines()]
effects=(out/'effects.txt').read_text().splitlines()
routes=(out/'routes.txt').read_text()
assert len(rows)==73 and len(effects)==13
for scenario in ['Tree','Bugs','Statue','Room','Plant','Pet']:
 assert 'Park'+scenario+': saved Bridge route' in routes
 for sign in ['1','2']:
  group=[r for r in rows if r[:2]==[scenario,sign]]
  assert [r[2] for r in group]==['UI','loss','gap','far','slow','cast']
  assert all(r[3:]==['0'] for r in group[:-1])
  assert group[-1][3]=='1' and int(group[-1][4])>50 and 0<float(group[-1][5])<=.15
  assert sum(l.startswith('Park'+scenario+' '+sign+' ') for l in effects)==1
  assert (out/('Park'+scenario+'-'+sign+'.png')).stat().st_size>1000
assert rows[-1][0]=='Pet'
switch,=[r for r in rows if r[1]=='3']
assert switch[:4]==['Room','3','cast','1'] and 0<float(switch[5])<=.15
assert 'ParkRoom 3 Room: cyber lines' in effects
for p in out.iterdir():
 if p.suffix in ['.txt','.tsv','.png']:shutil.copyfile(p,d/p.name)
e=dict(edits={p:sha(P(p)) for p in ['Assets/Scripts/MagicMR/RoomMagicVisual.cs', 'Assets/Resources/MagicMR/RoomPassthroughStyle.shader']},source=rev,run=run,inputs=len(files),restored=len(before),maxSampleGap=max(float(r[5]) for r in rows if r[2]=='cast'),minFreeGiB=min(i['freeRAMGiB'] for i in stats['samples']),hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log',*out.glob('*.png'),*out.glob('*.txt'),out/'casts.tsv']})
ref=read(d.parent/'park-circle-20261221/sources.json')
for path,digest in ref['reference'].items():
 assert hashlib.sha256(git('show',ref['hci']+':'+path)).hexdigest()==digest,path
e['hci']=dict(source=ref['hci'],hashes=ref['reference'])
(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())
print(e['maxSampleGap'],e['minFreeGiB'])
