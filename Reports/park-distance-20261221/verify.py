from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/park-distance-20261221')
old=d.parent/'scene-map-20261220'
rev='0044237d32cbf63aee02b2a1d5b1600eb296a21e'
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
base=d.parent/'android-pigment-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1860 and len(set(x['path'] for x in files))==1860
baseline=d/(d.name+'-BridgeRoutes-v1')
old=read(baseline/'source-input.json')['payloadFiles']
assert [x['path'] for x,y in zip(old[:1858],read(base/'candidate-input.json')['payloadFiles'],strict=True) if x!=y]==['Assets/Scripts/MagicMR/ParkController.cs']
edit='Assets/Scripts/MagicMR/ParkActor.cs'
assert [x['path'] for x,y in zip(files,old,strict=True) if x!=y]==[edit]
assert next(x['sha256'] for x in expected if x['path']==edit)==sha(P(edit))
failure=project/('.codex-tmp/park-bridge-route-checks-'+baseline.name)/'result.txt'
assert failure.read_text().startswith('PASS:')
shutil.copyfile(failure,d/'baseline.txt')
assert (out/'overlap.txt').read_text().splitlines()==[scene+' '+kind+' 24 safe' for scene in ('Statue','Room') for kind in ('fit','surface')]
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old[:1858]:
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
assert len(rows)==45 and len(effects)==11
for scenario in ['Tree','Bugs','Statue','Room','Plant','Pet']:
 assert 'Park'+scenario+': saved Bridge route' in routes
 group=[r for r in rows if r[0]==scenario]
 assert [r[2] for r in group[:6]]==['UI','loss','gap','far','slow','brief']
 assert all(r[1]=='4' and r[3:]==['0'] for r in group[:6])
 assert [r[1] for r in group[6:]]==(['1','2'] if scenario in ['Statue','Room','Plant'] else ['1'])
 for r in group[6:]:
  assert r[2:4]==['cast','1'] and int(r[4])>40 and 0<float(r[5])<=.15
  assert sum(l.startswith('Park'+scenario+' '+r[1]+' ') for l in effects)==1
 if scenario in ('Statue','Room'):
  assert scenario+' pending blocked, pinch anchored' in effects
  assert any(l.startswith('Park'+scenario+' 1 Confirm a ground') for l in effects)
 assert (out/('Park'+scenario+'-D.png')).stat().st_size>1000
for p in out.iterdir():
 if p.suffix in ['.txt','.tsv','.png']:shutil.copyfile(p,d/p.name)
e=dict(actor=sha(P(edit)),baselineInput=sha(baseline/"source-input.json"),baselineResult=sha(failure),source=rev,run=run,inputs=len(files),restored=len(before),maxSampleGap=max(float(r[5]) for r in rows if r[2]=='cast'),minFreeGiB=min(i['freeRAMGiB'] for i in stats['samples']),hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log',*out.glob('*.png'),*out.glob('*.txt'),out/'casts.tsv']})
ref=read(d.parent/'park-circle-20261221/sources.json')
for path,digest in ref['reference'].items():
 assert hashlib.sha256(git('show',ref['hci']+':'+path)).hexdigest()==digest,path
fist=git('show',ref['hci']+':Assets/Scripts/MagicMR/FistBurstGestureDetector.cs')
spec=git('show',ref['hci']+':Assets/Scripts/MagicMR/StudySpec.cs')
for key in [b'RightHandJoints',b'held > m_MaxBurstSeconds',b'held >= m_MinFistHoldSeconds',b'now - m_LastFireTime > 0.65f',b'GestureManager.Notify(EditDimension.Deconstruction']:assert key in fist
for key in [b'FistMinHoldSeconds = 0.04f',b'FistMaxBurstSeconds = 0.55f']:assert key in spec
e['hci']=dict(source=ref['hci'],hashes=ref['reference'])
from PIL import Image,ImageDraw
sheet=Image.new('RGB',(1080,416),'#111725')
draw=ImageDraw.Draw(sheet)
e['pixels']={}
for row,(scene,cm) in enumerate([('Tree',150),('Tree',250),('Room',150),('Room',250)]):
 totals=[0,0]
 for col,ms in enumerate([450,800,1200,1550]):
  name=f'Park{scene}-{cm}-{ms}.png'
  for k,folder in enumerate([failure.parent,out]):
   file=folder/name
   im=Image.open(file).convert("RGB")
   assert im.getpixel((0,0))==(0,0,0)
   area=sum(im.convert('L').histogram()[12:])
   assert area>0
   totals[k]+=area
   e['pixels'].setdefault(name,[]).append([area,sha(file)])
   if ms in (800,1550):
    x=116+(int(ms==1550)*2+k)*241
    sheet.paste(im.crop((264,166,504,258)),(x,24+row*98))
    draw.text((x,6),str(ms)+' ms   '+['before','after'][k],fill='white')
 print(scene,cm,totals)
 draw.text((8,50+row*98),scene+' '+str(cm/100)+'m',fill='white')
 assert totals[1]>totals[0]
sheet.save(d/'comparison.png')
(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())
print(e['maxSampleGap'],e['minFreeGiB'])
