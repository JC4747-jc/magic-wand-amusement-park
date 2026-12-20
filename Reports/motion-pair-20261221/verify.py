from pathlib import Path as P
from PIL import Image,ImageDraw
import hashlib,json,subprocess,shutil,re,sys
d=P(__file__).resolve().parent
base=d.parent/'android-canopy-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
read=lambda p:json.loads(p.read_bytes())
apk=read(base/'acceptance.json')
rev='72cd28327be6e7fecf8988b38a1c5305a87732a1'
assert apk['source']==rev and apk['sha256']==sha(base/(base.name+'-r14')/'AllScenesValidation.apk')
subprocess.run([sys.executable,base/'verify_inputs.py',rev],check=True,stdout=subprocess.PIPE)
assert sha(base/'candidate-input.json')==apk['proof']['candidate-input.json']
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
for suite,v in [('ab',3)]:
 run=d.name+'-'+suite+'-BridgeRoutes-v'+str(v)
 lab=d/run
 out=project/('.codex-tmp/park-bridge-route-checks-'+run)
 log=d.parent/'park-bridge-routes-20261122'/run
 files=read(lab/'source-input.json')['payloadFiles']
 assert files[:-2]==read(base/'candidate-input.json')['payloadFiles']
 assert [i['sha256'] for i in files[-2:]]==[sha(d/(suite+'.'+n+'.txt')) for n in ['cs','meta']]
 assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+x for x in ['','.meta']]
 stats=read(log/'resources.json')
 assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
 routes=(out/'routes.txt').read_text()
 effects=(out/'effects.txt').read_text().splitlines()
 rows=[l.split('\t') for l in (out/('swipes.tsv' if suite=='c' else 'casts.tsv')).read_text().splitlines()]

 import numpy as np
 from PIL import ImageSequence
 assert routes.count("saved Bridge route")==6 and sum(r[2]=="cast" for r in rows)==13
 assert len(rows)==73 and len(effects)==13
 assert 'watercolor wash' in effects[6] and 'cyber lines' in effects[7] and 'virtual window' in effects[8]
 assert all(r[3]=='1' and float(r[5])<=.15 if r[2]=='cast' else r[3]=='0' for r in rows)
 samples=[l.split() for l in (out/'samples.tsv').read_text().splitlines()]
 for f in out.iterdir():
  if f.suffix in ('.txt','.tsv'):shutil.copyfile(f,d/f.name)
 e=dict(source=rev,apk=apk['sha256'],run=run,restored=1840,minFree=min(i['freeRAMGiB'] for i in stats['samples']),hashes={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',lab/'source-input.json',*out.glob('*.*')]},clips={})

for tag,box in [('ParkStatue-2',(419,107,619,307)),('ParkRoom-1',(318,0,718,370)),('ParkRoom-2',(318,0,718,370)),('ParkRoom-3',(318,0,718,370))]:
 stream=[(n,float(t),float(progress)) for n,t,progress in samples if n.startswith(tag+'-')]
 assert len(stream)>14
 times=[t for n,t,p in stream]
 assert max(np.diff(times))<.15 and min(np.diff(times))>0
 images=[Image.open(out/(n+'.png')).convert('RGB').crop(box) for n,t,p in stream]
 duration=[round(dt*1000) for dt in np.diff(times)]+[100]
 info=dict(samples=len(stream),last=times[-1],maxGap=max(np.diff(times)))
 if tag=='ParkStatue-2':
  prog=[p for n,t,p in stream]
  assert max(prog)>.97 and min(prog)<.01
  spans=[]
  for im in images:
   rgb=np.array(im).astype(float)
   y,x=np.where((rgb.min(axis=2)>38)&(rgb.max(axis=2)-rgb.min(axis=2)<100))
   spans.append([int(x.max()-x.min()),int(y.min())])
  peak=np.argmin([y for x,y in spans])
  info.update(peak=float(times[peak]),minRow=spans[peak][1],startRow=spans[0][1],endRow=spans[-1][1])
  print(info)
  strip=Image.new('RGB',(1000,200))
  for j,k in enumerate([0,len(images)//4,peak,3*len(images)//4,-1]):strip.paste(images[k],(200*j,0))
  strip.save(d/'stretch.png')
  assert info['startRow']-info['minRow']>6 and abs(info['endRow']-info['startRow'])<5
 target=d/(tag+'.apng')
 images[0].save(target,format='PNG',save_all=True,append_images=images[1:],duration=duration,loop=0)
 with Image.open(target) as clip:
  step=0
  for frame in ImageSequence.Iterator(clip):
   remain=round(frame.info['duration'])
   while remain>0:
    assert np.array_equal(np.asarray(frame.convert('RGB')),np.asarray(images[step]))
    remain-=duration[step];step+=1
   assert remain==0
  assert step==len(images)
 info['sha256']=sha(target)
 e['clips'][tag]=info
 print(tag,info['samples'])
strip=Image.new('RGB',(1200,370))
for j in range(3):
 strip.paste(Image.open(out/f'ParkRoom-{j+1}.png').crop((318,0,718,370)),(j*400,0))
strip.save(d/'styles.png')
e['excluded']={}
for v in [1,2]:
 old=run[:-1]+str(v)
 folder=out.parent/(out.name[:-1]+str(v))
 e['excluded'][old]={p.name:sha(p) for p in [d/old/'source-input.json',log.parent/old/'unity.log',folder/'result.txt',folder/'casts.tsv',folder/'samples.tsv']}
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
