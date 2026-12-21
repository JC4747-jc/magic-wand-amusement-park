from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/rain-offset-7377ddd5')
old=d.parent/'scene-map-20261220'
rev='d21214ff69ad4248364e10cbd1a57c2b58f80e2c'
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
base=d.parent/'android-statue-fit-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead'] and read(base/'publication-receipt.json')['commit']==rev and len(old)==1860
actor="Assets/Scripts/MagicMR/ParkActor.cs"
assert [x for x,y in zip(expected,old) if x!=y]==[dict(path=actor,sha256=sha(d/'Actor.cs.txt'))]
assert [x['path'] for x in expected]==[x['path'] for x in old]
assert sha(base/(base.name+'-r17')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old:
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

states=[l.split('\t') for l in (out/'states.tsv').read_text().splitlines()]
routes=(out/'routes.txt').read_text()
assert 'Room Stop cleared 32 objects' in routes
assert len(rows)==len(states)==28
assert [r[:3] for r in rows]==[r.split('\t')[:3] for r in (d.parent/'matrix-7377ddd5/casts.tsv').read_text().splitlines()]
assert sha(P('Tools/run_room_magic_review_bounded.ps1'))==stats['launcherSha256'].lower()
data=[list(map(float,l.split())) for l in (out/'rain.tsv').read_text().splitlines()]
assert len(data)%3==0 and all(x[:2]==y[:2]==z[:2] and (x[2],y[2],z[2])==(0,1,2) for x,y,z in zip(data[::3],data[1::3],data[2::3]))
assert all(len(x)==11 and x[3]<x[4] and x[5]<x[6] and x[7]>0 for x in data)
times=sorted(set(x[0] for x in data))
assert times[0]<.5 and times[-1]>=3.2 and len(times)>20
assert set(x[1] for x in data)==set(range(24))
assert len(set(tuple(x[-3:]) for x in data))==1
def count(records):
 visible=[x for x in records if x[3]<1 and x[4]>0 and x[5]<1 and x[6]>0]
 inside=[x for x in visible if x[3]>=0 and x[4]<=1 and x[5]>=0 and x[6]<=1]
 return dict(total=len(records),inside=len(inside),partial=len(visible)-len(inside),outside=len(records)-len(visible),right=sum(x[4]>1 for x in records),top=sum(x[6]>1 for x in records),neverFullyInside=sorted(set(int(x[1]) for x in records)-set(int(x[1]) for x in inside)))
counts={k:count(data[i::3]) for i,k in enumerate(['observed','projectedCentered','projectedCentered65cm'])}
files='rain.tsv result.txt routes.txt casts.tsv states.tsv rain0.png rain1.png rain2.png Room-D.png stopped.png'.split()
files+=['offsets.tsv']+['offset-'+str(k)+'.png' for k in [0,8,16,24,32,45]]
offsets=[list(map(float,row.split())) for row in (out/'offsets.tsv').read_text().splitlines()]
assert [x[0] for x in offsets]==[0,.08,.16,.24,.32,.45]
for (depth,ratio,full,partial,miss),target in zip(offsets,[.5,.578125,.75,.921875,1,1]):
 assert abs(ratio-target)<.0002 and full+partial+miss>800
assert len({sum(x[2:]) for x in offsets})==1
assert sha(d/'Actor.cs.txt')==sha(d.parent/'rain-fit-7377ddd5/Actor.cs.txt')
for name in files:shutil.copyfile(out/name,d/name)
proof=dict(offsets=offsets,commit=rev,candidate=sha(d/"Actor.cs.txt"),baselineApk=package['sha256'],verified=stats['checkedAtUtc'],restored=len(before),inputCount=len(expected),samples=len(times),timeRange=[times[0],times[-1]],anchor=data[0][-3:],counts=counts,minimumSampledGiB=min(x['freeRAMGiB'] for x in stats['samples']),hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log',d/'verify.py',d/'run.ps1',d/'routes.cs.txt',d/'routes.meta.txt',*[d/name for name in files]]})
(d/'evidence.json').write_text(json.dumps(proof,indent=2))
print(len(times),proof['anchor'],counts)
