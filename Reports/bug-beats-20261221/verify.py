from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent='e5a8d04a30152c0bbfc0a90c0e86775cbcc40491'
prev=d.parent/'scene-map-20261220'
old=prev/'scene-map-20261220-RoomMagic-v5/source-input.json'
assert sha(old)==read(prev/'evidence.json')['runs']['RoomMagic']['files']['source-input.json']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
mesh='Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs'
base=d.parent/'bug-replay-20261221'
oldReport=read(base/'evidence.json')
assert sha(base/'evidence.json')=='d4c809166aec980119242428e1ebedeac7eb1210646f92553450b4e86a981034'
e={'parent':parent,'runs':{},'detector':sha(d.parent/'bugs-picf-20261220/results-r3.json')}
for tag in ['e','dance3']:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path'] in (actor,mesh):a['sha256']=sha(P(a['path']))
  if tag!='dance3' and a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d/'Replay.cs.txt')
 assert rows==read(m)['payloadFiles']
 out=P(r['captures']+'-'+run)
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 t=e['runs'][tag]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 lines=(out/'measurements.txt').read_text(encoding='utf-8-sig').splitlines()
 t['metrics']=[v for v in lines if ' dance ' not in v]
 if tag=='dance3':
  assert len([v for v in lines if 'switches=' in v])==4
  continue
 samples=list(csv.DictReader((out/'joints.csv').read_text(encoding='utf-8-sig').splitlines()))
 panel=Image.new('RGB',(1200,520))
 for j,sp in enumerate(['Cockroach','Spider']):
  steps=[float(k) for k,_ in itertools.groupby(v.split()[-1] for v in lines if v.startswith(sp+' dance ')) if float(k)!=0]
  assert steps==[.04,-.04]*3,steps
  events=[(v['actual'],v['accepted']) for v in samples if v['species']==sp and v['actual']!='None']
  assert events==[(k,'True') for k in ('Appearance','Agency','Rule','Deconstruction')]+[('Deconstruction','False')]
  t[sp]=dict(steps=steps,events=events)
  for i,key in enumerate(['before','dance','release','01-C-live']):
   if i==0:
    f=out.parent/'hci-bug-outcome-bug-replay-20261221-e'/(sp+'-dance.png')
    assert sha(f)==oldReport['runs']['e']['files'][f.name]
   else:f=out/(sp+'-'+key+'.png')
   im=Image.open(f).convert('RGB')
   panel.paste(im.crop((180,28,780,548)).resize((300,260),Image.Resampling.LANCZOS),(i*300,j*260))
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
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
