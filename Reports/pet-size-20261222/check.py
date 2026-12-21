from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/pet-size-20261222')
old=d.parent/'scene-map-20261220'
rev='ded11ca9ab26632ac477a0626205a20f7dee165a'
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
base=d.parent/'android-lock-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead']
changed=[(x,y) for x,y in zip(old,expected) if x!=y]
assert len(changed)==1 and len(old)==len(expected)
x,y=changed[0]
assert x['path']==y['path']=='Assets/Scripts/MagicMR/ParkController.cs'
assert y['sha256']==sha(d/'controller.cs.txt')
assert (d/'controller.cs.txt').read_bytes()==git('show',rev+':'+x['path']).replace(b'.82f : .35f',b'.82f : scenario==ParkScenario.Pet ? .48f : .35f')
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
from PIL import Image
import numpy as np
sizes={}
keys=[(a,str(b)) for a in ['Cat35','Cat48','Dog35','Dog48'] for b in range(1,5)]
for t in ['casts.tsv','states.tsv']:
 rows=[l.split('\t') for l in (out/t).read_text().splitlines()]
 assert {r[0] for r in rows}=={'Tree','Willow','Bugs','Room','Plant','Statue','Dog35','Dog48','Cat35','Cat48'}
 assert len(rows)==40 and [(r[0],r[1]) for r in rows if r[0].startswith(("Dog","Cat"))]==keys
proof={}
for a,b in keys:
 name=a+'-'+'ABCD'[int(b)-1]+'.png'
 im=np.asarray(Image.open(out/name).convert('RGB'))
 assert im.shape==(432,768,3)
 y,x=np.where(im[:,340:].max(axis=2)>12)
 assert x.min()>0 and x.max()<427 and y.min()>0 and y.max()<431
 sizes[name]=[int(x.min()+340),int(y.min()),int(x.max()+340),int(y.max()),len(x)]
for animal in ['Cat','Dog']:
 assert sizes[animal+'48-A.png'][-1]>sizes[animal+'35-A.png'][-1]
for n in ['source-input.json']:
 assert sha(lab/n)==stats['sourceMetadataSha256'].lower()
shutil.copyfile(log/'resources.json',d/'resources.json')
for name in [*sizes,'result.txt','casts.tsv','states.tsv','routes.txt']:
 shutil.copyfile(out/name,d/name)
 proof[name]=sha(d/name)
(d/'comparison.json').write_text(json.dumps(dict(base=rev,run=run,controller=sha(d/'controller.cs.txt'),source=sha(lab/'source-input.json'),restored=len(before),files=proof,rightSideBoundsAndPixels=sizes),indent=2))
print({k:v for k,v in sizes.items() if '-A.' in k})
