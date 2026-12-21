from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/statue-context-20261222')
old=d.parent/'scene-map-20261220'
rev='c80fbca847519fcf55b9751c5e4e71ba83d6bb7d'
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
assert package['source']==read(base/'candidate-input.json')['gitHead']
changed=[(x,y) for x,y in zip(old,expected) if x!=y]
assert len(changed)==1 and len(old)==len(expected)
x,y=changed[0]
assert x['path']==y['path']=='Assets/MagicMR/Park/ParkStatue.prefab'
assert y['sha256']==sha(d/'statue.prefab.txt')
assert sha(d/'statue.prefab.txt')=='5b915ff4a6601f6be0542b6cb346397ed3fc125523ab84653b42d3b574b52116' and x['sha256']=='ea884c426627bfbf0a8b06be78974eb1106549a2d0108a773e38dba91e00acdd'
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
names=['casts.tsv','states.tsv','result.txt']+['Scroll-%d.png'%i for i in range(1,5)]
assert len(rows)==28
text=(d/'statue.prefab.txt').read_text()
story=text.split("  story: '")[1].split("'\n")[0].split('\n\n    ')
assert len(story)==4 and [p.split(':')[0] for p in story]==['History','History','Fable','Fable']
assert all(p in (out/'states.tsv').read_text() for p in story)
assert '32.11.1 / 1972.118.82' in text and 'Our statue is fictional.' in text
for n in names:
 if n.endswith('.png'):
  with Image.open(out/n) as im:
   assert im.size==(768,432)
   im.verify()
 shutil.copyfile(out/n,d/n)
assert len({sha(d/n) for n in names[3:]})==4
shutil.copyfile(log/'resources.json',d/'resources.json')
(d/'comparison.json').write_text(json.dumps(dict(parent=rev,baseline=package['sha256'],prefab=y['sha256'],run=run,source=sha(lab/'source-input.json'),verified=datetime.datetime.now().astimezone().isoformat(),files={n:sha(d/n) for n in names}),indent=2))
print('PASS')
