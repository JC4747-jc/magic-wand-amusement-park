from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/room-hints-20261222')
old=d.parent/'scene-map-20261220'
rev='e882a852b53da4679565c6d685c2c03461355023'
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
next(k for k in old if k['path']=='Assets/MagicMR/Park/ParkStatue.prefab')['sha256']='5b915ff4a6601f6be0542b6cb346397ed3fc125523ab84653b42d3b574b52116'
assert sha(d/'statue.prefab.txt')=='5b915ff4a6601f6be0542b6cb346397ed3fc125523ab84653b42d3b574b52116'
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead']
changed=[(x,y) for x,y in zip(old,expected) if x!=y]
assert len(changed)==1 and len(old)==len(expected)
x,y=changed[0]
assert x['path']==y['path']=='Assets/Scripts/MagicMR/ParkController.cs'
assert y['sha256']==sha(d/'controller.cs.txt')
assert sha(d/'controller.cs.txt')=='b39db550bdb6832d66cfea051e993afde65930c1131cd2b795a12b324b243dfa' and x['sha256']=='ef57a0bdc580689d53cb19d00f3ba32bca643f90a6e5f680216974839f729794'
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
names=['casts.tsv','states.tsv','result.txt','hints.tsv']+['Room-'+i+'.png' for i in 'ABCD']
assert len(rows)==28 and [int(r[1]) for r in rows if r[0]=='Room']==[1,2,3,4]
a=git('show',rev+':'+y['path'])
b=(d/'controller.cs.txt').read_bytes()
def tips(src):
 return next(line for line in src.splitlines() if b'A Style: pinch' in line).split(b'"')[1]
assert a.replace(tips(a),tips(b))==b
events=[l.split('\t') for l in (out/'hints.tsv').read_text().splitlines()]
assert len(events)==8
for i in range(4):
 before,after=events[i*2:i*2+2]
 assert before[:2]==[str(i+1),'before'] and after[:2]==[str(i+1),'after']
 assert after[3]==tips(b).decode().replace('\\n','|')
 assert int(after[2])>=int(before[2]) and int(after[2])>=16
for n in names:
 if n.endswith('.png'):
  with Image.open(out/n) as im:
   assert im.size==(768,432)
   im.verify()
 shutil.copyfile(out/n,d/n)
shutil.copyfile(log/'resources.json',d/'resources.json')
(d/'comparison.json').write_text(json.dumps(dict(parent=rev,baselineAPK=package['sha256'],controller=y['sha256'],run=run,source=sha(lab/'source-input.json'),verified=datetime.datetime.now().astimezone().isoformat(),files={n:sha(d/n) for n in names}),indent=2))
print('PASS')
