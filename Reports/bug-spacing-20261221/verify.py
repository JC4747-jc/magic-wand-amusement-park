from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys
parent='94fe894b38abf5a1d6c9173d2c3d39b11820528d'
old=d.parent/'android-rain-20261221/candidate-input.json'
prior=read(d.parent/'pet-echo-20261221/checks.json')['parent']
subprocess.run([sys.executable,old.with_name('verify_inputs.py'),prior],check=True)
actor='Assets/Scripts/MagicMR/ParkActor.cs'
assert subprocess.check_output(['git','diff','--name-only',prior,parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines()==[actor]
initial=hashlib.sha256(subprocess.check_output(['git','show',parent+':'+actor])).hexdigest()
after=sha(P(actor))
assert after!=initial
panel=Image.new('RGB',(1440,480))
e={'parent':parent,'runs':{},'detector':sha(d.parent/'bugs-picf-20261220/results-r3.json')}
for tag in ['before','compact','dance6']:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path']==actor:a['sha256']=initial if tag=='before' else after
  if tag!='dance6' and a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d/'Replay.cs.txt')
 assert rows==read(m)['payloadFiles']
 out=P(r['captures']+'-'+run)
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 t=e['runs'][tag]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 lines=(out/'measurements.txt').read_text(encoding='utf-8-sig').splitlines()
 t['metrics']=[v for v in lines if ' dance ' not in v and ' gap ' not in v]
 if tag=='dance6':
  assert len([v for v in lines if 'switches=' in v])==4
  continue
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
   if tag=='compact':assert min(vals)>0
   else:assert min(vals)<0
   t[sp][camera]=dict(overlaps=sum(x<0 for x in vals),frames=len(data),minimum=min(vals),byFrame=data)
   print(tag,sp,camera,len(data),min(vals),sum(x<0 for x in vals))
  for i,key in enumerate(['dance','release']):
   im=Image.open(out/(sp+'-'+key+'.png')).convert('RGB')
   assert im.size==(960,640)
   panel.paste(im.resize((360,240),Image.Resampling.LANCZOS),((i*2+int(tag=='compact'))*360,j*240))
panel.save(d/'preview.png')
print([(k,v['minFreeGiB']) for k,v in e['runs'].items()])
timeline=list(csv.DictReader((out/'timeline.csv').read_text(encoding='utf-8-sig').splitlines()))
def margins(f):
 im=Image.open(f).convert('RGB')
 bg=im.getpixel((0,0))
 from PIL import ImageChops
 x,y,x2,y2=ImageChops.difference(im,Image.new('RGB',im.size,bg)).getbbox()
 assert min(x,y,im.width-x2,im.height-y2)>0,(f,x,y,x2,y2)
 return [x,y,im.width-x2,im.height-y2]
t['edgePixels']={}
grid=Image.new('RGB',(960,640))
for j,(sp,look) in enumerate(itertools.product(['Cockroach','Spider'],['natural','pixel'])):
 seq=[float(v['x']) for v in timeline if v['mode']=='complete' and v['species']==sp and v['appearance']==look]
 beats=[x for x,_ in itertools.groupby(seq)]
 assert beats==[0]+[.04,-.04]*3+[0],beats
 t[sp+look]=beats
 frames=sorted(out.glob(sp+'-'+look+'-*.png'))
 assert len(frames)==4
 for i,f in enumerate(frames):
  t['edgePixels'][f.name]=margins(f)
  grid.paste(Image.open(f).convert('RGB').resize((240,160),Image.Resampling.LANCZOS),(240*i,160*j))
grid.save(d/'steps.png')
project=P('D:/MagicMRSourceCandidate/20261120')
before=read(old.with_name('before.json'))
failed=project/'.codex-tmp'/('hci-bug-dance-'+d.name+'-dance3')/'Cockroach-pixel-03-return.png'
e['rejected']={'shot':sha(failed),'source':sha(d/(d.name+'-dance3')/'source-input.json')}
print('smallest margin',min(min(v) for v in t['edgePixels'].values()))
assert len(before)==1840 and all(sha(project/k)==v.lower() for k,v in before.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(before)
rejected=project/'.codex-tmp'/('hci-bug-outcome-'+d.name+'-final')/'measurements.txt'
e['rejected']['secondMetrics']=sha(rejected)
e['rejected']['secondSource']=sha(d/(d.name+'-final')/'source-input.json')
e['rejected']['thirdSource']=sha(d/(d.name+'-wide')/'source-input.json')
e['rejected']['thirdMetrics']=sha(project/'.codex-tmp'/('hci-bug-outcome-'+d.name+'-wide')/'measurements.txt')
e['rejected']['fourthSource']=sha(d/(d.name+'-dance5')/'source-input.json')
e['rejected']['fourthShot']=sha(project/'.codex-tmp'/('hci-bug-dance-'+d.name+'-dance5')/'Cockroach-natural-03-return.png')
e['actor']=after
e['initial']=initial
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
