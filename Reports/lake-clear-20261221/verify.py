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
for suite,v in [('ab',1)]:
 run=d.name+'-'+suite+'-BridgeRoutes-v'+str(v)
 lab=d/run
 out=project/('.codex-tmp/park-bridge-route-checks-'+run)
 log=d.parent/'park-bridge-routes-20261122'/run
 files=read(lab/'source-input.json')['payloadFiles']
 expected=read(base/'candidate-input.json')['payloadFiles']
 delta=read(d/'delta.json')
 assert len(delta)==2 and all(sha(P(p))==h for p,h in delta.items())
 for item in expected:
  if item['path'] in delta:item['sha256']=delta[item['path']]
 assert files[:-2]==expected
 assert 'Shader error' not in (log/'unity.log').read_text(errors='replace')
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
 e=dict(baseSource=rev,baseApk=apk['sha256'],changes=delta,run=run,restored=1840,minFree=min(i['freeRAMGiB'] for i in stats['samples']),hashes={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',lab/'source-input.json',*out.glob('*.*')]},clips={})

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

box=(318,0,718,370)
names=['unmasked','ParkRoom-3','lake']
images=[Image.open(out/(name+'.png')).convert('RGB').crop(box) for name in names]
old,new,lake=[np.asarray(im,dtype=int) for im in images]
y,x=np.indices(lake.shape[:2])
# Select the largest continuous occupied column band in the no-wash
# reference. The virtual target handles are separate, cyan islands.
occupied=lake.max(axis=2)>1
columns=np.flatnonzero(occupied.any(axis=0))
bands=np.split(columns,np.flatnonzero(np.diff(columns)>1)+1)
band=max(bands,key=len)
mask=occupied&(x>=band[0])&(x<=band[-1])
assert np.all(occupied[~mask].sum()>0) and mask.sum()>occupied.sum()*.98
print('band',band[0],band[-1], 'outside',int((occupied&~mask).sum()))
def changed(frame):
 return np.max(abs(frame-lake),axis=2)>2
a,b=changed(old),changed(new)
stats=dict(lakePixels=int(mask.sum()),before=int((a&mask).sum()),after=int((b&mask).sum()),clearBefore=int((a&~mask).sum()),clearAfter=int((b&~mask).sum()))
print(stats)
sheet=Image.new('RGB',(1200,370))
for j,im in enumerate(images):sheet.paste(im,(j*400,0))
sheet.save(d/'comparison.png')
assert stats['lakePixels']>15000 and stats['before']>200 and stats['after']<.03*stats['before']
assert stats['clearAfter']>.78*stats['clearBefore']>1000
stats.update(firstColumn=int(band[0]),lastColumn=int(band[-1]),otherChanged=int((b&occupied&~mask).sum()))
e['sameFrame']=stats
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
