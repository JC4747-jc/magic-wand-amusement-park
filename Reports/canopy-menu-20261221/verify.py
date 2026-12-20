from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/canopy-menu-20261221')
e={'parent':'6507c7832a586fa926d9bccbd65e4bf6dd10c46f'}
import subprocess,sys
parent=e['parent']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
subprocess.run([sys.executable,base.parent/'android-distance-20261221/verify_inputs.py',parent],check=True)
e['actor']=sha(P(actor))
hci='eae26868f857a7607a9fa2973fe9bc88c0260740'
e['hci']={'commit':hci}
for n,markers in [('SwipeGestureDetector',['speed < m_SwipeSpeedThreshold','var horizontal = new Vector3(delta.x, 0f, delta.z)']),('StudySpec',['SwipeSpeedThreshold = 0.85f','SwipeMinHorizontalRatio = 0.65f','SwipeCooldownSeconds = 0.5f'])]:
 source=subprocess.check_output(['git','show',hci+':Assets/Scripts/MagicMR/'+n+'.cs'])
 assert all(m.encode() in source for m in markers)
 e['hci'][n]=hashlib.sha256(source).hexdigest()
other=Image.new("RGB",(960,640))
sheet=Image.new('RGB',(1200,800))
for variant,trial in [('season',1),('willow',2)]:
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
 original=read(P('Reports/android-distance-20261221/candidate-input.json'))
 diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
 print(diff)
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs',actor,'Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs','Assets/Scripts/Perception/ParkSharedInterface.cs']
 assert files[diff[-2]]==sha(P(diff[-2]))
 e['mesh']=files[diff[-2]]
 assert files['Assets/Scripts/Perception/ParkSharedInterface.cs']==sha(P('Assets/Scripts/Perception/ParkSharedInterface.cs'))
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
 if variant=='season':
  old=base.parent/'canopy-blade-20261221'
  photo=old/'main-spring.png'
  assert sha(photo)==read(old/'evidence.json')['season1']['hashes']['main-spring.png']
  pair=Image.new('RGB',(960,384))
  for idx,source in enumerate([photo,out/'main-spring.png']):
   pair.paste(Image.open(source).convert('RGB').crop((0,375,480,759)),(480*idx,0))
  pair.save(base/'layout.png')
 import numpy as np
 for img in out.glob("main-*.png"):
  current=np.asarray(Image.open(img).convert("RGB"))
  prior=project/('.codex-tmp/miti360-hci-'+variant+'-canopy-live-20261221-'+variant+('-r5' if variant=='season' else '-r2'))/img.name
  previous=read(base.parent/'canopy-live-20261221/evidence.json')[variant+('5' if variant=='season' else '2')]
  assert sha(prior)==previous['hashes'][img.name]
  old=np.asarray(Image.open(prior).convert("RGB"))
  assert current.shape==old.shape==(1024,1024,3)
  def occupied(a):return int(np.count_nonzero(np.max(a[261:615,364:837],axis=2)>10))
  e[img.name]={'before':sha(prior),'after':sha(img),'occupiedBefore':occupied(old),'occupiedAfter':occupied(current)}
  print(img.name,occupied(old),occupied(current))
  assert occupied(current)<occupied(old)*.4
  shutil.copyfile(img,base/img.name)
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
 blade=(out/'blade.tsv').read_text().splitlines()
 vertices=np.array([list(map(float,row.split()[1:])) for row in blade if row.startswith('v ')])
 faces=np.array([list(map(int,row.split()[1:])) for row in blade if row.startswith('f ')])
 assert vertices.shape==(98,3) and faces.shape==(192,3) and faces.min()==0 and faces.max()==97
 edges=collections.Counter((int(u),int(v)) for f in faces for u,v in zip(f,np.roll(f,1)))
 assert len(edges)==576 and all(n==1 and edges[v,u]==1 for (u,v),n in edges.items())
 a,b,c=vertices[faces].transpose(1,0,2)
 areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
 volume=float(np.sum(a*np.cross(b,c))/6)
 assert areas.min()>1e-6 and volume>0
 if variant=='season':
  shutil.copyfile(out/'blade.tsv',base/'blade.tsv')
  e['blade']=dict(minArea=float(areas.min()),volume=volume,sha=sha(out/'blade.tsv'))
 assert sha(out/'blade.tsv')==e['blade']['sha']
 rows=[list(map(float,line.split())) for line in (out/'boundary.tsv').read_text().splitlines()]
 assert len(rows)==32 and {(sign,mm,ms) for sign,mm,ms,a,b in rows}=={(sign,mm,ms) for sign in [-1,1] for mm in [30,45] for ms in [30,33.333,35,35.29,35.4,40,41.667,50]}
 for sign,mm,ms,a,b in rows:
  assert a==1 and b==int(mm/ms>=.85),(sign,mm,ms,a,b)
 angles=[float(row.split()[-1]) for row in (out/'ring.tsv').read_text().splitlines()]
 assert len(angles)>=4 and max(angles)-min(angles)>10
 for name in ['boundary.tsv','ring.tsv']:
  shutil.copyfile(out/name,base/(key+'-'+name))
  e[key+name]=sha(out/name)
 samples=list(csv.reader((out/'swipe.tsv').read_text().splitlines(),delimiter='\t'))
 assert len(samples)==events['Rule']*7
 speeds=[]
 for i,(index,dt,dx,expected,actual) in enumerate(samples):
  assert int(index)==i%7+1 and actual==expected
  if actual=='Rule':
   assert float(dt)>0 and float(dx)/float(dt)>=.85
   speeds.append(float(dx)/float(dt))
 assert len(speeds)==events['Rule']
 e[key+'swipe']=dict(speed=speeds,sha=sha(out/'swipe.tsv'))
 shutil.copyfile(out/'swipe.tsv',base/(key+'-swipe.tsv'))
 if variant=='season':
  assert 'moving_leaves=24' in (out/'gust-motion.txt').read_text() and 'zero active leaves' in (out/'winter-gust.txt').read_text()
  older=project/'.codex-tmp/miti360-hci-season-canopy-swipe-20261221-season-r2'
  oldmeta=read(base.parent/'canopy-swipe-20261221/evidence.json')['season2']['hashes']
  e['markers']={}
  for name in ['main-spring.png','summer-gust.png','spring-first.png','fall-14.png']:
   assert sha(older/name)==oldmeta[name]
   counts=[]
   for location in [older,out]:
    photo=Image.open(location/name).convert('RGB')
    if name=='summer-gust.png':
     if location==older: pair=Image.new('RGB',(1200,600))
     pair.paste(photo.resize((600,600),Image.Resampling.LANCZOS),(0 if location==older else 600,0))
     if location==out:pair.save(base/'summer.png')
    frame=np.asarray(photo).astype(int)
    red,green,blue=frame.transpose(2,0,1)
    cyan=(red<30)&(green>140)&(blue>140)
    # Include both original dark bronze and brighter gold. Omit the left menu in the main view.
    rgb=frame[510:550,334:430] if name=='main-spring.png' else frame[545:660,265:400]
    r,g,b=rgb.transpose(2,0,1)
    warm=(r>80)&(r>g*1.4)&(g>1.6*b)
    counts.append(dict(cyan=int(cyan.sum()),warm=int(warm.sum()),median=np.median(rgb[warm],axis=0).tolist()))
   if name!='main-spring.png':assert counts[1]['cyan']<30
   # Autumn leaves cross the ring and would contaminate the color estimate.
   if name!='fall-14.png':
    assert counts[1]['warm']>counts[0]['warm'] and counts[1]['median'][1]>1.5*counts[0]['median'][1]
   e['markers'][name]=dict(before=counts[0],after=counts[1],source=oldmeta[name])
  fall=[line.split() for line in (out/'fall.txt').read_text().splitlines()]
  orbit=[line.split() for line in (out/'orbit.txt').read_text().splitlines()]
  frames=[]
  ages=[]
  for idx,(seq,age,total,height,spread) in enumerate(fall):
   pts=[pt for pt in orbit if pt[0]==seq]
   assert idx==int(seq) and int(total)==len(pts)==24
   assert sorted(int(pt[1]) for pt in pts)==list(range(24))
   assert abs(sum(float(pt[3]) for pt in pts)/24-float(height))<.0001
   assert abs(max(float(pt[2]) for pt in pts)-min(float(pt[2]) for pt in pts)-float(spread))<.0001
   ages.append(float(age))
   frames.append(Image.open(out/f'fall-{idx:02d}.png').convert('RGB').resize((500,500),Image.Resampling.LANCZOS))
  assert ages[0]<.1 and ages[-1]>2 and float(fall[0][3])>.35 and float(fall[-1][3])<.04
  ticks=[round(t*100) for t in ages]
  times=[10*(y-x) for x,y in zip(ticks,ticks[1:])]+[200]
  assert min(times)>0
  gif=base/'autumn.gif'
  frames[0].save(gif,save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2)
  check=Image.open(gif)
  assert check.n_frames==len(ages)
  for i in range(check.n_frames):
   check.seek(i)
   assert check.info['duration']==times[i]
   if i in (1,13,24):check.convert('RGB').save(base/f'preview-{i}.png')
  e['autumn']=dict(frames=len(ages),seconds=ages[-1]-ages[0],sha=sha(gif),positions=len(orbit))
  for name in ['fall.txt','orbit.txt','gust-motion.txt','winter-gust.txt']:
   shutil.copyfile(out/name,base/name)
  shots=['spring-first' ,'spring-mid','spring-late']
  lines=(out/'foliage.txt').read_text().splitlines()
  assert lines==['summer-gust petals=0 leaves=24']+[name+' petals=16 leaves=8' for name in shots]
  for i,name in enumerate(shots):
   shot=Image.open(out/(name+'.png')).convert('RGB')
   assert shot.size==(800,800)
   sheet.paste(shot.resize((400,400),Image.Resampling.LANCZOS),(i*400,0))
  shutil.copyfile(out/'foliage.txt',base/(key+'-foliage.txt'))
  shots+=['summer-gust','fall-14','winter-gust']
 else:shots=['01-dark','02-lash-motion','04-scar-detail','07-treasure-detail']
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
 print(variant,n,e[key]['minFreeGiB'],events)
other.save(base/'regression.png')
sheet.save(base/'comparison.png')
before=read(base.parent/'android-distance-20261221/before.json')
assert len(before)==1840 and all(sha(project/k)==v.lower() for k,v in before.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(before)
e['failedTrials']={}
for lab in base.glob(base.name+'-*-r*'):
 if not lab.is_dir():continue
 variant,trial=lab.name[len(base.name)+1:].split('-r')
 if variant+trial in e:continue
 out=project/('.codex-tmp/miti360-hci-'+variant+'-'+lab.name)
 failure=(out/'result.txt').read_text().splitlines()[0]
 assert failure.startswith('FAIL:'),failure
 e['failedTrials'][lab.name]=dict(reason=failure,hashes={p.name:sha(p) for p in (lab/'source-input.json',lab/'service-resources.json',out/'result.txt',out/'menu-time.txt',out/'live.jsonl',out/'public-picf-chain.txt',lab/'headroom.json') if p.exists()})
(base/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
