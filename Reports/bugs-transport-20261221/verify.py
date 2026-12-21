from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,re,statistics
parent='f33ff660dd3b35bbdc7325436e98eba306cafa42'
base=d.parent/'android-barkview-20261221'
old=base/'candidate-input.json'
assert sha(old)==read(base/'acceptance.json')['proof']['candidate-input.json']
e=dict(parent=parent,runs={},testedSource=read(old)['gitHead'],scope='Online candidate, repeated development images, synthetic right eye, head and hands. Manual Bugs selection.')
for tag in sys.argv[1:]:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d/'Replay.cs.txt')
 assert rows==read(m)['payloadFiles']
 out=P(r['captures']+'-'+run)
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 t=e['runs'][tag]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 lines=(out/'measurements.txt').read_text(encoding='utf-8-sig').splitlines()
 t['metrics']=[v for v in lines if ' dance ' not in v]
 samples=list(csv.DictReader((out/'joints.csv').read_text(encoding='utf-8-sig').splitlines()))
 panel=Image.new('RGB',(1650,440))
 for j,sp in enumerate(['Cockroach','Spider']):
  steps=[float(k) for k,_ in itertools.groupby(v.split()[-1] for v in lines if v.startswith(sp+' dance ')) if float(k)!=0]
  assert steps==[.04,-.04]*3,steps
  events=[(v['actual'],v['accepted']) for v in samples if v['species']==sp and v['actual']!='None']
  assert events==[(k,'True') for k in ('Appearance','Agency','Rule','Deconstruction')]+[('Deconstruction','False')]
  t[sp]=dict(steps=steps,events=events)
  for i,key in enumerate(['00-before-C','dance','01-C-live','02-D-coins','03-Undo-restored']):
   im=Image.open(out/(sp+'-'+key+'.png')).convert('RGB')
   panel.paste(im.resize((330,220),Image.Resampling.LANCZOS),(i*330,j*220))

 receipt=read(d/run/'service-resources.json')
 assert receipt['nativeExit']==0 and not receipt['guardStops'] and receipt['sourceBase']==parent
 assert sha(d/run/'service.log')==receipt['serviceLogSha256']
 t['receipt']=sha(d/run/'service-resources.json')
 t['serviceMinGiB']=min(x['freeRAMGiB'] for x in receipt['samples'])
 rows=(out/'frames.tsv').read_text().splitlines()
 observed={int(k):float(v) for k,v in re.findall(r'\[ParkDetection\] frame=(\d+) capture_to_reply_ms=([0-9.]+)',(log/'unity.log').read_text(errors='replace'))}
 assert len(rows)==int(lines[-1].split('serial=')[-1])
 prior=0
 ids={}
 table=['species,frame,ms,confidence,id,status,latency']
 for j,line in enumerate(rows,1):
  sp,k,ts,status,raw=line.split('\t',4)
  f=json.loads(raw)
  assert int(k)==f['frame_id']==j and int(ts)==f['timestamp']>prior
  prior=int(ts)
  assert f['scene']=='bugs' and f['status']=='OK' and f['model_validation']=='UNVALIDATED'
  assert f['weights_sha256']==receipt['inputs']['bugs.pt']
  obj,=f['detections']
  assert obj['class']==sp and obj['confidence']>=.5
  assert (j in observed)==status.startswith('TRANSLATION_ONLY: UNVALIDATED')
  assert obj['instance_id']==ids.setdefault(sp,obj['instance_id'])
  table.append(f"{sp},{j},{ts},{obj['confidence']},{ids[sp]},{status},{observed.get(j,'')}")
 assert len(set(ids.values()))==2
 for sp,key in ids.items():
  assert any(x.startswith(sp+' '+key+' selected ') for x in lines)
 t.update(frames=len(rows),locations=len(observed),medianMs=statistics.median(observed.values()),p95Ms=statistics.quantiles(observed.values(),n=100,method='inclusive')[94])
 (d/(tag+'-frames.csv')).write_text('\n'.join(table)+'\n')
 panel.save(d/(tag+'-preview.png'))
 print(tag,len(rows),len(observed),t['medianMs'],t['p95Ms'])
assert e['runs']
images=P('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4/bugs/valid/images')
e['images']={p.name:sha(p) for p in [images/('inat-photo-'+n+'.jpg') for n in ['773551260','700644731']]}
e['inputs']=receipt['inputs']
e['script']=sha(d/'Replay.cs.txt')
e['manifest']=sha(old)
project=P('D:/MagicMRSourceCandidate/20261120')
assert {x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==read(base/'before.json')
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
