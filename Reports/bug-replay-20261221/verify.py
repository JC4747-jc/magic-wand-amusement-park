from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent='0adb08004626c714aaadb32949078ad0083f2263'
prev=d.parent/'scene-map-20261220'
old=prev/'scene-map-20261220-RoomMagic-v5/source-input.json'
assert sha(old)==read(prev/'evidence.json')['runs']['RoomMagic']['files']['source-input.json']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
assert P(actor).read_bytes()==subprocess.check_output(['git','show',parent+':'+actor]).replace(b'Mathf.Floor(t*6)%2',b'Mathf.Min(5,Mathf.FloorToInt(t*6))%2')
e={'parent':parent,'runs':{},'detector':sha(d.parent/'bugs-picf-20261220/results-r3.json')}
for tag in ['e','f','dance']:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path']==actor:a['sha256']=sha(P(actor))
  if tag!='dance' and a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d/'Replay.cs.txt')
 assert rows==read(m)['payloadFiles']
 out=P(r['captures']+'-'+run)
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 t=e['runs'][tag]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 lines=(out/'measurements.txt').read_text(encoding='utf-8-sig').splitlines()
 t['metrics']=[v for v in lines if ' dance ' not in v]
 if tag=='dance':
  assert len([v for v in lines if 'switches=' in v])==4
  continue
 samples=list(csv.DictReader((out/'joints.csv').read_text(encoding='utf-8-sig').splitlines()))
 panel=Image.new('RGB',(1100,440))
 for j,sp in enumerate(['Cockroach','Spider']):
  steps=[float(k) for k,_ in itertools.groupby(v.split()[-1] for v in lines if v.startswith(sp+' dance ')) if float(k)!=0]
  assert steps==[.04,-.04]*3,steps
  events=[(v['actual'],v['accepted']) for v in samples if v['species']==sp and v['actual']!='None']
  assert events==[(k,'True') for k in ('Appearance','Agency','Rule','Deconstruction')]+[('Deconstruction','False')]
  t[sp]=dict(steps=steps,events=events)
  for i,key in enumerate(['00-before-C','dance','01-C-live','02-D-coins','03-Undo-restored']):
   im=Image.open(out/(sp+'-'+key+'.png')).convert('RGB')
   panel.paste(im.resize((220,220),Image.Resampling.LANCZOS),(i*220,j*220))
 if tag=='e':panel.save(d/'preview.png')
print([(k,v['minFreeGiB']) for k,v in e['runs'].items()])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
timeline=list(csv.DictReader((out/'timeline.csv').read_text(encoding='utf-8-sig').splitlines()))
grid=Image.new('RGB',(760,760))
for j,(sp,look) in enumerate(itertools.product(['Cockroach','Spider'],['natural','pixel'])):
 seq=[float(v['x']) for v in timeline if v['mode']=='complete' and v['species']==sp and v['appearance']==look]
 beats=[x for x,_ in itertools.groupby(seq)]
 assert beats==[0]+[.04,-.04]*3+[0],beats
 t[sp+look]=beats
 for i,f in enumerate(sorted(out.glob(sp+'-'+look+'-*.png'))):
  grid.paste(Image.open(f).convert('RGB').resize((190,190),Image.Resampling.LANCZOS),(190*i,190*j))
grid.save(d/'steps.png')
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
