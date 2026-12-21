from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/effects-card-20261221')
e={'parent':'349351b9dea5a615861aaa6d14fec8b0ce07d2c1'}
import subprocess,sys
parent=e['parent']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
subprocess.run([sys.executable,base.parent/'android-card-20261221/verify_inputs.py',parent],check=True)
e['actor']=sha(P(actor))
hci='eae26868f857a7607a9fa2973fe9bc88c0260740'
e['hci']={'commit':hci}
for n,markers in [('SwipeGestureDetector',['speed < m_SwipeSpeedThreshold','var horizontal = new Vector3(delta.x, 0f, delta.z)']),('StudySpec',['SwipeSpeedThreshold = 0.85f','SwipeMinHorizontalRatio = 0.65f','SwipeCooldownSeconds = 0.5f'])]:
 source=subprocess.check_output(['git','show',hci+':Assets/Scripts/MagicMR/'+n+'.cs'])
 assert all(m.encode() in source for m in markers)
 e['hci'][n]=hashlib.sha256(source).hexdigest()
other=Image.new("RGB",(960,640))
sheet=Image.new('RGB',(1200,800))
for variant,trial in [('willow',1)]:
 key=variant+str(trial)
 run=base.name+'-'+variant+'-r'+str(trial)
 lab=base/run
 project=P('D:/MagicMRSourceCandidate/20261120')
 out=project/('.codex-tmp/miti360-hci-'+variant+'-'+run)
 log=P('Reports/public-tree-miti360-hci-20261122')/run
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 src=read(lab/'source-input.json')
 files={r['path']:r['sha256'] for r in src['payloadFiles']}
 original=read(P('Reports/android-card-20261221/candidate-input.json'))
 diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs']
 assert files[actor]==e['actor']
 assert src['replayBinding'].lower()==sha(log.parent/'staging-season-willow/fixture.json')
 staged=read(lab/'staged-delta.json')
 for f in staged:
  p=project/f['path']
  assert (sha(p) if p.exists() else None)==f['oldSha256']
 assert files["Assets/Editor/HciSeasonTreeChecks.cs"]==sha(base/("willow.cs" if variant=="willow" else "winter.cs"))
 for name in ['Miti360TreeHciReplay.cs','Miti360TreeHciReplay.cs.meta']:
  assert files['Assets/Editor/'+name]==sha(base/'TreeLive.cs.txt' if name.endswith('.cs') else P('Reports/gust-20261218')/name)
 
 focus=(out/'focus.txt').read_text().splitlines()
 assert len(focus)>2 and focus[0].startswith("frame=6 focus=False preview=True statusX=-") and all("focus=True preview=False statusX=0" in row for row in focus[1:])
 assert len(focus)==(3 if variant=='season' else 4)
 assert all('menuX=-0.47' in row for row in focus)
 rays=(out/'rays.tsv').read_text().splitlines()
 assert [row.split()[0] for row in rays]==(['spring'] if variant=='season' else ['natural','dark'])
 for row in rays:
  label,count,probes,left,right,gap=row.split()
  assert (int(count),int(probes))==(19,171) and float(left)>.01 and float(right)<.32 and float(gap)>3
 shutil.copyfile(out/'rays.tsv',base/(key+'-rays.tsv'))
 e[key+'rays']=dict(rows=rays,sha=sha(out/'rays.tsv'))
 shutil.copyfile(out/'focus.txt',base/(key+'-focus.txt'))
 route=(out/'route.txt').read_text().splitlines()
 assert len(route)==2 and route[0].startswith('Assets/Scenes/BridgeStereoFusion.unity') and route[1].startswith('Assets/Scenes/ParkTree.unity')
 trace=(out/'public-picf-chain.txt').read_text()
 n,identity=re.search(r'acceptedReplies=(\d+) stableSelectedId=(\S+) repeatedStereoPair=True',trace).groups()
 service=read(lab/'service-resources.json')
 fixture=read(log.parent/'staging-season-willow/fixture.json')
 for pair,folder in [('close','000002'),('empty','000003')]:
  for side in ('left.gray','right.gray'):
   assert fixture['files'][pair+'-'+side]==service['inputs'][folder+'/'+side]
 assert service['editorStartGiB']>=6 and service['serviceStartGiB']>=5
 assert min(read(lab/'headroom.json')[-3:])>=5
 e[key+'Startup']=dict(editorGiB=service['editorStartGiB'],serviceGiB=service['serviceStartGiB'],gate=sha(lab/'headroom.json'))
 assert service['sourceBase']==parent and not service['guardStops'] and service['nativeExit']==0
 assert service['serviceLogSha256']==sha(lab/'service.log')
 assert service['inputs']['tree.pt']=='3851dfbf39ed2a076b1f39215cc22dba64eb5646f282bf964703785b0bed6a41'
 packets=[json.loads(x) for x in (out/'live.jsonl').read_text().splitlines()]
 assert len(packets)==int(n)>30
 pilot=base.parent/'public-tree-miti360-pilot-20261122'
 annotations={}
 for sub in ['000002','000003']:
  f=pilot/sub/'input.json'
  assert service['inputs'][sub+'/left.jpg']==sha(f.parent/'left.jpg')
  annotations[sub]=dict(metadata=sha(f),annotation=read(f)['annotationBox'],species=read(f)['species'])
 def overlap(b,gt):
  x,y,u,v=b
  X,Y,U,V=gt
  a=max(0,min(u,U)-max(x,X))*max(0,min(v,V)-max(y,Y))
  return a/((u-x)*(v-y)+(U-X)*(V-Y)-a)
 scores=[overlap(t['bbox'],annotations['000002']['annotation']) for j,pkt in enumerate(packets) if j!=4 for t in pkt['detections'] if t['instance_id']==identity and t['class_name']=='Tree']
 assert len(scores)==len(packets)-1 and min(scores)>.5
 assert not packets[4]['detections'] and annotations['000003']['annotation']==[208,103,475,379]
 menu=(out/'menu-time.txt').read_text().splitlines()
 assert [l.split()[0] for l in menu]==['warm','selected']
 e[key+'Quality']=dict(annotated=annotations,distinctImages=2,positiveMinIoU=min(scores),missed='000003',menuSeconds=menu)
 ids=list(range(2,len(packets)+2))
 assert [int(x) for x in re.findall(r'^frame=(\d+)',trace,re.M)]==ids
 assert 'frame=6 status=NO_TARGET tracked=False' in trace
 assert [int(x) for x in re.findall(r'^frame=(\d+) .*tracked=True',trace,re.M)]==[4,*ids[7:]]
 for i,r in enumerate(packets):
  assert r['frame_id']==ids[i] and (not i or r['timestamp']>packets[i-1]['timestamp'])
  assert r['weights_sha256']==service['inputs']['tree.pt'] and r['model_validation']=='PUBLIC_MITI360_TREE_RESEARCH_ONLY'
  assert (r['width'],r['height'],r['scene'],r['status'])==(640,480,'tree','OK')
  if i==4:assert not r['detections']
  else:assert sum(t['class_name']=='Tree' and t['confidence']>=.5 and t['instance_id']==identity for t in r['detections'])==1
 assert abs(float(re.search(r'axialMetres=([\d.]+)',trace)[1])-1.66)<.08
 assert 'selected='+identity+' from=productionPointPinch syntheticHands=True' in trace
 timing=(out/'gesture-timing.txt').read_text().splitlines()
 assert len(timing)==(4 if variant=='season' else 1) and all(x.endswith('events=1') for x in timing)
 events=collections.Counter(r['dimension'] for r in csv.DictReader((out/'synthetic-events.csv').read_text(encoding='utf-8-sig').splitlines()) if r['event_type']=='park_action_accepted')
 assert all(events[v]>0 for v in ['Appearance','Agency','Rule','Deconstruction'])
 assert (out/'result.txt').read_text().startswith('PASS:')
 shots=['01-dark','02-lash-motion','04-scar-detail','07-treasure-detail']
 assert all((out/(name+'.png')).exists() for name in shots)
 if variant=='willow':
  probes=[list(map(float,x.split())) for x in (out/'probes.tsv').read_text().splitlines()]
  assert [x[0] for x in probes]==[7,71,73,72] and all(y[1]-x[1]>=3 and y[2]>x[2] for x,y in zip(probes,probes[1:]))
  shutil.copyfile(out/'probes.tsv',base/'probes.tsv')
  e['probes']=sha(base/'probes.tsv')
  chest=read(out/'chest-coins.json')
  assert chest['coinCount']==7 and chest['stateRestored'] and [v['name'] for v in chest['views']]==['front','upper']
  for v in chest['views']:
   assert len(v['coinVisiblePixels'])==len(v['coinSilhouettePixels'])==7
   assert all(a>.55*b>0 for a,b in zip(v['coinVisiblePixels'],v['coinSilhouettePixels']))
  shutil.copyfile(out/'chest-coins.json',base/'chest-coins.json')
  e['coins']=sha(base/'chest-coins.json')
  for i,name in enumerate(shots[-3:]):sheet.paste(Image.open(out/(name+'.png')).convert('RGB').resize((400,400),Image.Resampling.LANCZOS),(i*400,400))
 if shots:
  for i,name in enumerate(shots[-3:]):
   other.paste(Image.open(out/(name+'.png')).convert('RGB').resize((320,320),Image.Resampling.LANCZOS),(i*320,320*int(variant=='willow')))
  for name in ['route.txt','public-picf-chain.txt','gesture-timing.txt','result.txt']:
   shutil.copyfile(out/name,base/(key+'-'+name))
 e[key]=dict(serviceInputs=service['inputs'],maxGapMs=max(b['timestamp']-a['timestamp'] for a,b in zip(packets,packets[1:])),serviceMinFreeGiB=min(r['freeRAMGiB'] for r in service['samples']),replies=int(n),instance=identity,actionsIncludingSetup=events,inputs=len(files),restored=len(staged),minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']),shots=shots,hashes={p.name:sha(p) for p in [out/'live.jsonl',lab/'service-resources.json',lab/'service.log',base/'TreeLive.cs.txt',log/'resources.json',log/'unity.log',lab/'source-input.json',base/('willow.cs' if variant=='willow' else 'winter.cs'),out/'synthetic-events.csv',*out.glob('*.txt'),*out.glob('*.png')]})

other.crop((0,320,960,640)).save(base/'willow.png')
(base/'willow.json').write_text(json.dumps(e,indent=2))
