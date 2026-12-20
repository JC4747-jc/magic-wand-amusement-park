from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/canopy-swipe-20261221')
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
for variant,trial in [('season',2),('willow',1)]:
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
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs',actor]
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
 assert all('menuX=-0.445' in row for row in focus)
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
  older=project/'.codex-tmp/miti360-hci-season-canopy-distance-20261221-season-r6'
  oldmeta=read(base.parent/'canopy-distance-20261221/evidence.json')['season6']['hashes']
  e['markers']={}
  for name in ['fall-14.png','summer-gust.png','spring-first.png']:
   assert sha(older/name)==oldmeta[name]
   counts=[]
   for location in [older,out]:
    red,green,blue=np.asarray(Image.open(location/name).convert('RGB')).transpose(2,0,1).astype(int)
    cyan=(red<30)&(green>140)&(blue>140)
    bronze=(red>80)&(red>green*1.4)&(blue<25)
    counts.append([int(cyan.sum()),int(bronze[545:660,265:400].sum())])
   assert counts[0][0]>700 and counts[1][0]<30 and counts[0][1]<30 and counts[1][1]>300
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
