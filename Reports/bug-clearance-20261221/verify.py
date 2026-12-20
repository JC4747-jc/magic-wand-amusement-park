from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys
parent='60c0cd59db981442c4b383cd101dc3a97c3d5670'
old=d.parent/'android-lake-20261221/candidate-input.json'
prior=read(old)['gitHead']
subprocess.run([sys.executable,d/'audit.py'],check=True)
actor='Assets/Scripts/MagicMR/ParkActor.cs'
assert not subprocess.check_output(['git','diff','--name-only',prior,parent,'--','Assets','Packages','ProjectSettings'])
initial=hashlib.sha256(subprocess.check_output(['git','show',parent+':'+actor])).hexdigest()
after=sha(P(actor))
assert after!=initial
panel=Image.new('RGB',(1440,480))
e={'parent':parent,'runs':{},'detector':sha(d.parent/'bugs-picf-20261220/results-r3.json')}
for tag in ['mask','wide','arc']:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path']==actor:a['sha256']=initial if tag=='mask' else '8e3ca9f5b5cd64dc130e3b07926a17de34a10fa12b00ed83a99dbe260042c31a' if tag=='wide' else after
  if tag!='dance6' and a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d/'Replay.cs.txt')
 assert rows==read(m)['payloadFiles']
 out=P(r['captures']+'-'+run)
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 t=e['runs'][tag]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 lines=(out/'measurements.txt').read_text(encoding='utf-8-sig').splitlines()
 t['metrics']=[v for v in lines if ' dance ' not in v and ' gap ' not in v]
 samples=list(csv.DictReader((out/'joints.csv').read_text(encoding='utf-8-sig').splitlines()))

 for j,sp in enumerate(['Cockroach','Spider']):
  steps=[float(k) for k,_ in itertools.groupby(v.split()[-1] for v in lines if v.startswith(sp+' dance ')) if float(k)!=0]
  assert steps==[.04,-.04]*3,steps
  events=[(v['actual'],v['accepted']) for v in samples if v['species']==sp and v['actual']!='None']
  assert events==[(k,'True') for k in ('Appearance','Agency','Rule','Deconstruction')]+[('Deconstruction','False')]
  t[sp]=dict(steps=steps,events=events)
  for camera in ('fixed','main'):
   data={}
   for l in lines:
    if not l.startswith(sp+' gap '+camera+' '):continue
    _,_,_,frame,count,gap=l.split()
    data[int(frame)]=min(float(gap),data.get(int(frame),float('inf')))
   assert len(data)>35
   vals=list(data.values())
   assert min(vals)>0
   t[sp][camera]=dict(overlaps=sum(x<0 for x in vals),frames=len(data),minimum=min(vals),byFrame=data)
   print(tag,sp,camera,len(data),min(vals),sum(x<0 for x in vals))
  if tag=='wide':continue
  for i,key in enumerate(['dance','release']):
   im=Image.open(out/(sp+'-'+key+'.png')).convert('RGB')
   assert im.size==(960,640)
   panel.paste(im.resize((360,240),Image.Resampling.LANCZOS),((i*2+int(tag=='arc'))*360,j*240))
panel.save(d/'preview.png')
print([(k,v['minFreeGiB']) for k,v in e['runs'].items()])
from pathlib import Path as P
from PIL import Image, ImageChops
import numpy as np,sys
import cv2
cv2.setNumThreads(1)
def distance_transform_edt(x):return cv2.distanceTransform(x.astype("uint8"),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
def layer(path):
 im=Image.open(path).convert('RGB')
 a=np.asarray(im,dtype=int)
 mask=np.max(abs(a-a[0,0]),axis=2)>6
 y,x=np.where(mask)
 return im,mask,min(x.min(),y.min(),959-x.max(),639-y.max())
comparison=Image.new('RGB',(1200,600))
for j,tag in enumerate(['mask','wide','arc']):
 t=e['runs'][tag]
 run=d.name+'-'+tag
 root=P(read(d.parent/'bug-effect-review-20261120'/run/'resources.json')['captures']+'-'+run)
 for i,sp in enumerate(['Cockroach','Spider']):
  samples=[]
  for path in sorted(root.glob(sp+'-body-*.png')):
   body,a,ea=layer(path)
   notes,b,eb=layer(path.with_name(path.name.replace('-body-','-notes-')))
   assert min(ea,eb)>0
   gap=float(distance_transform_edt(~a)[b].min())
   samples.append(dict(frame=path.stem,intersection=int((a&b).sum()),gap=gap,edge=int(min(ea,eb))))
  assert len(samples)>=12
  worst=min(samples,key=lambda k:(k['gap'],-k['intersection']))
  count=sum(x['intersection']>0 for x in samples)
  print(tag,sp,count,len(samples),worst)
  if tag=='mask':assert count>0
  if tag=='arc':assert count==0 and worst['gap']>5
  t[sp]['bodyComparison']=samples
  body,a,_=layer(root/(worst['frame']+'.png'))
  notes,b,_=layer(root/(worst['frame'].replace('-body-','-notes-')+'.png'))
  body.paste(notes,mask=Image.fromarray(b))
  comparison.paste(body.crop((80,20,880,620)).resize((400,300),Image.Resampling.LANCZOS),(400*j,300*i))
comparison.save(d/'comparison.png')
project=P('D:/MagicMRSourceCandidate/20261120')
assert read(old.parent/'before.json')=={p.relative_to(project).as_posix():sha(p) for sub in ('Assets','Packages','ProjectSettings') for p in (project/sub).rglob('*') if p.is_file()}
rejected=d.name+'-before'
bad=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-'+rejected)
assert 'Gesture/policy mismatch' in (bad/'result.txt').read_text()
e['excluded']={p.name:sha(p) for p in [bad/'result.txt',bad/'joints.csv',d/rejected/'source-input.json',d.parent/'bug-effect-review-20261120'/rejected/'unity.log']}
e.update(actor=after,baseline=initial,restored=1840,scenes=sha(d/'scenes.json'))
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
