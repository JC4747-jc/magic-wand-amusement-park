from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/room-stop-20261222')
old=d.parent/'scene-map-20261220'
rev='4a8405a999466414056e6d2729c906a2347e505e'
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
base=d.parent/'android-gap-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead'] and read(base/'publication-receipt.json')['commit']==rev and expected==old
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
from PIL import Image
import numpy as np
def rgb(p):return np.asarray(Image.open(p).convert('RGB'))
def rows(n):return [x.split('\t') for x in (out/n).read_text().splitlines()]
fade=rows('fade.tsv')
assert v==2
lost=d.name+'-BridgeRoutes-v1'
prior=project/('.codex-tmp/park-bridge-route-checks-'+lost)
meta=d/lost/'source-input.json'
priorRows=read(meta)['payloadFiles']
assert priorRows[:-2]==expected and priorRows[-2]['sha256']==sha(d/'loss.cs.txt') and priorRows[-1]==files[-1]
priorLog=d.parent/'park-bridge-routes-20261122'/lost/'resources.json'
previous=read(priorLog)
assert previous['passed'] and previous['sourceMetadataSha256'].lower()==sha(meta)
assert (prior/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
loss=[r.split('\t') for r in (prior/'fade.tsv').read_text().splitlines()]
assert .15<float(loss[-1][1])<.21 and loss[-1][2:]==['0.00000','False']
assert float(loss[-2][2])>.25 and loss[-2][3]=='True'
assert [s.split('\t')[1] for s in (prior/'casts.tsv').read_text().splitlines() if s.startswith('Room\t')]==list('12334')
assert fade[0]==['0','0.0000','1.00000','True']
assert all(r[0]=='1' for r in fade[1:])
assert all(float(a[1])<=float(b[1]) and float(a[2])>=float(b[2]) for a,b in zip(fade,fade[1:]))
assert fade[-1][2:]==['0.00000','False'] and .23<float(fade[-1][1])<.65
assert any(.2<float(r[2])<.8 and r[3]=='True' for r in fade)
for name in ['casts.tsv','states.tsv']:
 table=rows(name)
 assert len(table)==29 and [r[1] for r in table if r[0]=='Room']==list('12334')
 assert all(row[6].startswith('Accepted:') for row in rows('casts.tsv'))
refs=[d.parent/n for n in ['matrix-37a550a8','matrix-5c6afcdb']]
tree={}
for c in ['Tree','Willow']:
 for i in 'ABCD':
  n=f'{c}-{i}.png'
  for ref in refs:assert sha(ref/n)==read(ref/'evidence.json')['samples'][n]['sha256']
  a,b=[rgb(ref/n)[:,330:].max(axis=2)>12 for ref in refs]
  tree[n]=float((a&b).sum()/(a|b).sum())
shutil.copyfile(prior/'fade.tsv',d/'loss.tsv')
artifacts={'loss.tsv':sha(d/'loss.tsv')}
pixels={}
for n in ['Room-before-stop.png','Room-fading.png','Room-stopped.png','Room-recast.png','fade.tsv','states.tsv','casts.tsv','result.txt','routes.txt']:
 shutil.copyfile(out/n,d/n)
 artifacts[n]=sha(d/n)
 if n.endswith('.png'):
  a=rgb(d/n)
  assert a.shape==(432,768,3)
  pixels[n]=int((a[:180,400:650].max(axis=2)>12).sum())
print(fade[-1],len(fade),pixels)
assert pixels['Room-stopped.png']==0 and min(pixels['Room-before-stop.png'],pixels['Room-recast.png'])>100
assert stats['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
report=dict(interruption=dict(at=float(loss[-1][1]),manifest=sha(meta),resources=sha(priorLog),casts=sha(prior/'casts.tsv')),source=rev,apk=package['sha256'],run=run,utc=stats['checkedAtUtc'],manifest=sha(lab/'source-input.json'),resources=sha(log/'resources.json'),unity=sha(log/'unity.log'),restored=len(before),treeIoU=tree,visiblePixels=pixels,seconds=float(fade[-1][1]),samples=len(fade),files=artifacts)
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
