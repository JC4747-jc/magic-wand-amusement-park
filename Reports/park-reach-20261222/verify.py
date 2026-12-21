from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/park-reach-20261222')
old=d.parent/'scene-map-20261220'
rev='b3b941702427c618742674999ba2b63a41cd7465'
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
base=d.parent/'android-plantreach-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
controllerPath='Assets/Scripts/MagicMR/ParkController.cs'
assert package['source']=='a9598aee41559b2459977acb0300919cfe740a47'
assert len(expected)==len(old)
source_changes={'Assets/Scripts/MagicMR/PointFlowerMorph.cs':sha(d/'PointFlowerMorph.cs.txt'),'Assets/Scripts/MagicMR/ParkActor.cs':sha(d/'ReachActor.cs.txt'),controllerPath:sha(d/'ReachController.cs.txt'),'Assets/Scripts/Perception/ParkSharedInterface.cs':sha(d/'ParkSharedInterface.cs.txt')}
del source_changes["Assets/Scripts/MagicMR/PointFlowerMorph.cs"]
assert {a['path']:a['sha256'] for a,b in zip(expected,old) if a!=b}==source_changes
assert next(i for i in old if i['path']==controllerPath)['sha256']==hashlib.sha256(git('show',rev+':'+controllerPath)).hexdigest()
assert all(a['path']==b['path'] for a,b in zip(expected,old))
assert sha(base/(base.name+'-r17')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old:
  proc.stdin.write((rev+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['reach-routes.cs.txt','routes.meta.txt']]
assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+e for e in ['','.meta']]
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
stats=read(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
rows=[l.split('\t') for l in (out/'casts.tsv').read_text().splitlines()]

states=[l.split('\t') for l in (out/'states.tsv').read_text().splitlines()]
routes=(out/'routes.txt').read_text()
from PIL import Image
assert stats['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
for case in ("Tree","Willow","Bugs","Pet","Statue","Room","Plant","Flower"):
 assert case+" far pinch blocked and prompted" in routes
 assert case+" independent near sample fixed in world" in routes
for msg in ('Plant independent near sample fixed in world','Flower independent near sample fixed in world','Flower projected 3 cm brush offset','Room right UI hover and pinch preserved lamp until Stop button','Stale UI hand still ends Room effects','Room preview has a stationary near cast point'):
 assert msg in routes,msg
cases='Tree Bugs Statue Room Plant Pet Willow Flower'.split()
timeline=[line.split('\t') for line in (out/'timeline.tsv').read_text().splitlines()]
assert len(timeline)==128 and len(rows)==len(states)==32
detail=[]
for i,(row,state) in enumerate(zip(rows,states,strict=True)):
 case=cases[i//4]
 j=i%4
 assert row[:2]==state[:2]==[case,str(j+1)] and row[2]==['Appearance','Agency','Rule','Deconstruction'][j]
 assert int(state[2])>=int(row[5]) and float(state[3])>.3
 assert int(state[2])>int(timeline[4*i][4])
 if case=='Flower':assert state[4]==row[6]==['Point flower palette changed','Point flower is breathing and turning','Morphing: sphere','Point flower scatters and regroups'][j]
 phases=[]
 for phase,entry in zip(('before','early','peak','end'),timeline[4*i:4*i+4],strict=True):
  tag,frame,seconds,age,revision=entry
  assert tag==case+'-'+'ABCD'[j]+'-'+phase
  if phases:assert int(frame)>phases[-1]['frame'] and float(seconds)>phases[-1]['seconds']
  source=out/(tag+'.png')
  with Image.open(source) as img:assert img.size==(768,432) and img.convert('RGB').getbbox()
  phases.append(dict(file=source.name,sha256=sha(source),frame=int(frame),seconds=float(seconds),age=float(age),revision=int(revision)))
 assert phases[0]['age']==-1 and phases[1]['age']>=.179 and abs(phases[2]['age']-float(state[3]))<.002 and phases[3]['age']>=1.249
 assert phases[2]['revision']==int(state[2])
 detail.append(dict(case=case,dimension=row[2],gap=float(row[4]),feedback=state[4],phases=phases))
for file in ['result.txt','routes.txt','timeline.tsv','casts.tsv','states.tsv']:
 shutil.copyfile(out/file,d/file)
evidence=dict(parent=rev,checked=stats['checkedAtUtc'],source=source_changes,run=run,restored=len(restored),scope='Unity Editor, saved Bridge, synthetic hands and virtual actors only',hashes={p.name:sha(p) for p in [log/'unity.log',log/'resources.json',lab/'source-input.json',d/'reach-routes.cs.txt',d/'run.ps1',d/'verify.py',d/'routes.txt',d/'casts.tsv',d/'states.tsv',d/'timeline.tsv']},samples=detail)
(d/'evidence.json').write_bytes(json.dumps(evidence,indent=2).encode())
print(len(rows),len(timeline),max(r['gap'] for r in detail),sha(d/'evidence.json'))
