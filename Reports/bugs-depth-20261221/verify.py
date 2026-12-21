from pathlib import Path as P
import hashlib,json,subprocess,csv,itertools
from PIL import Image
d=P(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,re,statistics
parent='ff5c031561835ce28f215b785e1acf1244a3c62c'
base=d.parent/'android-headhud-20261221'
old=base/'candidate-input.json'
assert sha(old)==read(base/'acceptance.json')['proof']['candidate-input.json']
e=dict(parent=parent,runs={},baseSource=read(old)['gitHead'],scope='Online candidate, repeated development images, synthetic right eye, head and hands. Manual Bugs selection.')
for tag in sys.argv[1:]:
 run=d.name+'-'+tag
 log=d.parent/'bug-effect-review-20261120'/run
 r=read(log/'resources.json')
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and sha(m)==r['sourceMetadataSha256'].lower()
 assert sha(d.parent/'bugs-current-20261220/bounded.ps1')==r['launcherSha256'].lower()
 rows=read(old)['payloadFiles']
 for a in rows:
  if a['path']=='Assets/Editor/HciBugOutcomeChecks.cs':a['sha256']=sha(d.parent/'bugs-neighbor-bridge-20261221/Pinch.cs.txt')
  if a['path']=='Assets/Scripts/MagicMR/ParkController.cs':
   if tag.startswith('positive-on'):a['sha256']=sha(d.parents[1]/a['path'])
   else:assert a['sha256']=='06acfa0b76f38ffec313d4ede7b80c97c0c6035634eb5ec0a0f98014b62c4f8c'
   e.setdefault('controllers',{})[tag]=a['sha256']
  if a['path']=='Assets/Scripts/Perception/ParkStereoReceiver.cs':
   a['sha256']=sha(d.parents[1]/a['path'])
   e['receiver']=a['sha256']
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
  if sp=='Cockroach':
   assert events.pop()==('Appearance','True')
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
 cases={int(num):name for name,num in (x.split() for x in (out/'cases.tsv').read_text().splitlines())}
 probes=['647738957','640964060','625863741','554187722','735968772','424795616','398995277','768534151']+["shadow","wide","40070042","281400452","516418164","529964184","609857750","732160620"]
 t['inputs']=receipt['inputs']
 t['probes']={k:[] for k in probes+['negative']}
 seen={}
 for line in (out/'probe.tsv').read_text().splitlines():
  case,num,reps,good,tracked,selected=line.split('\t')
  assert int(num) not in seen and case in probes
  seen[int(num)]=(case,int(reps),int(good),tracked,selected)
 assert len(seen)==6*len(probes)
 assert list(cases.values())==['gap','resume',*probes,'negative','pair','second','single','empty']
 case='solo'
 track={}
 assert 'survivor selection True old=False active=True' in lines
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
  case=cases.get(j,case)
  det=f['detections'] or []
  if case!='solo':
   assert (j in observed)==status.startswith('TRANSLATION_ONLY: UNVALIDATED')
   if case in ['gap','empty']:assert not det and status=='NO_TARGET'
   if case=='resume':assert len(det)==1 and det[0]['instance_id']==ids['Spider']
   if case=='pair':
    t.setdefault('first',[]).append(dict(frame=j,status=status,boxes=[(x['class'],x['confidence']) for x in det]))
   if case=='second':
    assert sorted(x['class'] for x in det)==['Cockroach','Spider']
    for x in det:assert x['confidence']>=.5 and x['instance_id']==track.setdefault(x['class'],x['instance_id'])
   if case=='single':assert len(det)==1 and det[0]['instance_id']==track['Cockroach']
   if case in t['probes']:
    summaries=t['probes'][case]
    info=dict(frame=j,status=status,detections=[[x['class'],x['confidence'],x['instance_id']] for x in det])
    info['boxes']=[x['bbox'] for x in det]
    if case!='negative':
     name,n,g,tr,sel=seen.pop(j)
     assert name==case and n==len(summaries)+1
     info.update(good=g,tracked=tr,selected=sel)
    summaries.append(info)
   for x in det or [{}]:
    table.append(f"{case}-{x.get('class','')},{j},{ts},{x.get('confidence','')},{x.get('instance_id','')},{status},{observed.get(j,'')}")
   continue
  obj,=f['detections']
  assert obj['class']==sp and obj['confidence']>=.5
  assert (j in observed)==status.startswith('TRANSLATION_ONLY: UNVALIDATED')
  assert obj['instance_id']==ids.setdefault(sp,obj['instance_id'])
  table.append(f"{sp},{j},{ts},{obj['confidence']},{ids[sp]},{status},{observed.get(j,'')}")
 assert len(t['first'])==10
 assert all(v['selected']=='-' for k in probes for v in t['probes'][k])
 assert not seen and all(len(v)==6 for v in t['probes'].values())
 assert 'pair selected '+track['Cockroach']+' then '+track['Spider'] in lines
 assert 'recast pixel '+track['Cockroach'] in lines
 assert 'recovered after three '+ids['Spider'] in lines
 assert len(set(ids.values()))==2
 for sp,key in ids.items():
  assert any(x.startswith(sp+' '+key+' selected ') for x in lines)
 t.update(frames=len(rows),locations=len(observed),medianMs=statistics.median(observed.values()),p95Ms=statistics.quantiles(observed.values(),n=100,method='inclusive')[94])
 (d/(tag+'-frames.csv')).write_text('\n'.join(table)+'\n')
 panel.save(d/(tag+'-preview.png'))
 print(tag,len(rows),len(observed),t['medianMs'],t['p95Ms'])
assert e['runs']
images=P('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4/bugs/valid/images')
e['images']={p.name:sha(p) for p in [images/('inat-photo-'+n+'.jpg') for n in ['773551260','700644731','710617067']]}
e['images']['commons-115691381.jpg']=sha(images.parents[2]/'room/valid/images/commons-115691381.jpg')

assert len(e['runs'])==len(sys.argv)-1
prior=d.parent/'bugs-overlap-20261221/evidence.json'
assert sha(prior)=='ef38ba12332c58d3ecc1c0bc3f767fa3dd1ebe3fec5a84ee4ce7ee59ad84f91f'
e['comparison']=sha(prior)
before=read(prior)['runs']['positive-r1']
for tag,r in e['runs'].items():
 stage=P("D:/MagicMRSourceCandidate")/d.name
 cfg=stage/(d.name+'-'+tag+'.json')
 assert sha(cfg)==r['inputs']['test-config']
 assert bool(read(cfg)['bugs'].get('deduplicate_overlaps'))==tag.startswith('positive-on')
 for a in read(d.parent/'bugs-neighbors-20261221/candidate.json')['items']:
  if a['split']=='train-multi' or '123049918' in a['source']:
   assert r['inputs'][P(a['source']).name]==a['image']
 for name,group in r['probes'].items():
  if name=='negative':
   assert all(not x['detections'] and x['status']=='NO_TARGET' for x in group)
  elif name in before['probes']:
   def signature(rows):return [[v[:2] for v in x['detections']] for x in rows]
   assert signature(group)==signature(before['probes'][name])
  else:
   tracked=sorted(x.split('@')[1] for x in group[-1]['tracked'].split(',') if x)
   trials=[line.split() for line in r['metrics'] if line.startswith('neighbor '+name+' ')]
   assert sorted(x[3] for x in trials)==tracked
   assert all((x[4]=='accepted=True')==(x[5]=='selected='+x[3]) for x in trials)
   print(tag,name,len(group[-1]['detections']),len(tracked),sum(x[4]=='accepted=True' for x in trials))
 assert all(len(x['boxes'])==2 for x in r['first'])
 for n in ('scene_router.py','test_scene_router.py','scene_protocol.py'):
  assert r['inputs'][n]==sha(d.parents[1]/'object-detection-demo'/n)
 label=tag.split('-')[0]
 assert r['inputs']['bugs.pt']=={'silver':'185c29586ab0f07fee5f845fe6daccf7bc648996916d4ab27a331347bcaa5f1b','positive':'863d2a49d253afa1eaff4bfa756f6fdf9e680b3e7ef0311c0092066d4e495d19'}[label]
 for folder,prefix in [('bugs-contrast-20261221',''),('silverfish-20261221',''),('silverfish-20261221','long-')]:
  for row in read(d.parent/folder/(prefix+'binding.json'))['records']:
   if row['side']=='dev-eval':
    assert r['inputs'][row['key']+'.jpg']==row['frame']
assert all({k:v for k,v in r['inputs'].items() if k not in ['bugs.pt','test-config']}=={k:v for k,v in receipt['inputs'].items() if k not in ['bugs.pt','test-config']} for r in e['runs'].values())
e['scripts']={s:sha(d.parent/'bugs-neighbor-bridge-20261221'/s) for s in ('Pinch.cs.txt',)}
e['manifest']=sha(old)
project=P('D:/MagicMRSourceCandidate/20261120')
assert {x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==read(base/'before.json')
e['restored']=len(read(base/'before.json'))
for tag,r in e['runs'].items():
 assert 'negative tracks ' in str(r['metrics'])
 assert 'first pair tracked=' in str(r['metrics'])
 for name,group in r['probes'].items():
  if name=='negative':continue
  count=0
  for item in group:
   count+=int(item['status'].startswith('TRANSLATION_ONLY'))
   assert count==item['good']
   if item['tracked']:assert count>=3
 print(tag,[s for s in r['metrics'] if s.startswith(('first pair','negative tracks'))])
oldRun=d.parent/'bugs-neighbor-bridge-20261221/evidence.json'
assert sha(oldRun)=='99d59c04cd8969000b9ffc60934c01782fc823fbc9f05735504b491aa79c2e6c'
e['prior']=sha(oldRun)
old=read(oldRun)['runs']['positive-on2']
assert len(e['runs'])==1
aim=e['runs'][tag]
assert aim['inputs']==old['inputs']
def count_trials(r,k):
 return [x.split()[4] for x in r['metrics'] if x.startswith('neighbor '+k+' ')]
for k in aim['probes']:
 for x,y in zip(old['probes'][k],aim['probes'][k],strict=True):
  assert x['boxes']==y['boxes'] and [v[:2] for v in x['detections']]==[v[:2] for v in y['detections']]
  if k!='529964184':
   assert len(x.get('tracked','').split(','))==len(y.get('tracked','').split(','))
for k in probes[8:]:
 assert count_trials(aim,k) and set(count_trials(aim,k))=={'accepted=True'}
assert 'first pair switched' in aim['metrics']
assert count_trials(old,'529964184')==['accepted=True']
assert count_trials(aim,'529964184')==['accepted=True']*2
assert any(x.startswith('false-pinch 398995277 ') and 'accepted=True' in x for x in aim['metrics'])
trace=[x.split() for x in (log/'unity.log').read_text(errors='replace').splitlines() if x.startswith('[BugDepth] ')]
e['depth']=trace
for i,frame in enumerate(aim['probes']['529964184']):
 ids={v[2] for v in frame['detections']}
 event,=[x for x in trace if int(x[1])==frame['frame'] and x[2] in ids]
 assert event[5]=='4' and int(event[6])>=5 and event[-1]=='True'
 assert abs(float(event[7])-40)<1 and abs(float(event[8])-40)<1
 assert (set(v.split('@')[1] for v in frame['tracked'].split(',') if v)==(ids if i>=2 else set()))
print(len(trace),trace[0])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
