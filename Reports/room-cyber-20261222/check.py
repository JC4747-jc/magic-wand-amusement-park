from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/room-cyber-20261222')
old=d.parent/'scene-map-20261220'
rev='b440fb5c74b845fcb6b1cf6def29a472a9f33724'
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
next(k for k in old if k['path']=='Assets/Scripts/MagicMR/ParkController.cs')['sha256']='b39db550bdb6832d66cfea051e993afde65930c1131cd2b795a12b324b243dfa'
assert old==expected and sha(d/'controller.cs.txt')=='b39db550bdb6832d66cfea051e993afde65930c1131cd2b795a12b324b243dfa'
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
from PIL import Image,ImageChops
assert len(rows)==30 and [r[1] for r in rows if r[0]=='Room']==list('121134')
trace=[l.split('\t') for l in (out/'mix.tsv').read_text().splitlines()]
assert [r[1] for r in trace if r[-1]=='True']==list('012')
assert all(float(r[4])==1 for r in trace)
times=[float(r[0]) for r in trace]
assert max(b-a for a,b in zip(times,times[1:]))<=.15 and times==sorted(times)
assert [int(r[2]) for r in trace if r[-1]=='True']==[1,2,1]
results=[]
for i in range(3):
 vals=[float(r[3]) for r in trace if int(r[1])==i]
 assert vals[-1]==float(i==1)
 if i:
  assert vals==sorted(vals,reverse=i==2)
  assert len(set(vals))>=5 and vals[0]==float(i==2)
 def image(kind):
  im=Image.open(out/f'{kind}-{i}.png').convert('RGB')
  assert im.size==(768,432)
  return im
 a,b=image('Wash'),image('Lake')
 ref=b.crop((348,104,457,282))
 assert min(ref.convert('L').getextrema())<110 and ref.convert('L').getextrema()[1]>145
 diff=ImageChops.difference(a,b)
 assert not diff.crop((348,104,457,282)).getbbox()
 visible=sum(max(rgb)>8 for rgb in diff.crop((460,192,625,350)).get_flattened_data())
 assert visible>500
 results.append(dict(style=i==1 and 'cyber' or 'watercolor',frames=len(vals),distinctMix=len(set(vals)),washPixels=visible,lakeChanged=0))
names=['casts.tsv','states.tsv','result.txt','mix.tsv']+[f'{k}-{i}.png' for i in range(3) for k in ['Lake','Wash']]
for n in names:shutil.copyfile(out/n,d/n)
shutil.copyfile(log/'resources.json',d/'resources.json')
(d/'audit.json').write_text(json.dumps(dict(parent=rev,run=run,results=results,source=sha(lab/'source-input.json'),verified=datetime.datetime.now().astimezone().isoformat(),files={n:sha(d/n) for n in names}),indent=2))
print(results)
