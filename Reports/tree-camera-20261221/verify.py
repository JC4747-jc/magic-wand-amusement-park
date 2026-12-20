from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections

read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/tree-camera-20261221')
e={'parent':'e1c680ab3770e9722674e38faf6570921fa3f873'}
import subprocess,sys
assert sys.argv[1].isdigit()
parent=e['parent']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
subprocess.run([sys.executable,base.parent/'android-lake-repeat-20261221/verify_inputs.py',parent+'^^^'],check=True)
assert subprocess.check_output(['git','diff','--name-only',parent+'^^^',parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines()==[actor.replace('Actor.cs','Actor.NaturalTrees.cs'),actor,actor.replace('Actor','Controller'),actor.replace('ParkActor','TabletopGestureRules')]
e['actor']=sha(P(actor))
trees='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
e['trees']=sha(P(trees))
assert subprocess.check_output(['git','show',parent+':'+trees])==P(trees).read_bytes()
park=actor.replace('Actor','Controller')
rules=actor.replace('ParkActor','TabletopGestureRules')
e['park']=sha(P(park))
e['rules']=sha(P(rules))
for path in [park,rules]:assert subprocess.check_output(['git','show',parent+':'+path])==P(path).read_bytes()
ui='Assets/Scripts/Perception/ParkSharedInterface.cs'
e['ui']=sha(P(ui))
assert subprocess.check_output(['git','show',parent+':'+actor])==P(actor).read_bytes()
prior=read(base.parent/'winter-undo-20261221/evidence.json')['season3']
assert sha(base.parent/'winter-undo-20261221/season3-06-winter.png')==prior['hashes']['06-winter.png']


for variant,trial in [('season',int(sys.argv[1]))]:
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
 original=read(P('Reports/android-lake-repeat-20261221/candidate-input.json'))
 diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
 print(diff)
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs',trees,actor,park,rules,ui] and files[trees]==e['trees']
 assert files['Assets/Scripts/Perception/ParkSharedInterface.cs']==sha(P('Assets/Scripts/Perception/ParkSharedInterface.cs'))
 assert files[actor]==e['actor'] and files[park]==e['park'] and files[rules]==e['rules']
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
 assert len(focus)==(5 if variant=='season' else 4)
 assert all('menuX=-0.445' in row for row in focus)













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
 assert service['sourceBase']==parent and not service['guardStops'] and service['nativeExit']==0
 assert service['serviceLogSha256']==sha(lab/'service.log')
 assert service['inputs']['tree.pt']=='3851dfbf39ed2a076b1f39215cc22dba64eb5646f282bf964703785b0bed6a41'
 packets=[json.loads(x) for x in (out/'live.jsonl').read_text().splitlines()]
 assert len(packets)==int(n)>30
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
 if variant=='season':
  assert 'moving_leaves=24' in (out/'gust-motion.txt').read_text() and 'zero active leaves' in (out/'winter-gust.txt').read_text()
  shots=['spring-first','spring-mid','spring-late']
  lines=(out/'foliage.txt').read_text().splitlines()
  assert lines==['summer-gust petals=0 leaves=24']+[name+' petals=16 leaves=8' for name in shots]
  shots=['06-winter','winter-gust','undo-winter','spring-mid','chain-autumn','chain-summer']
  chain=(out/'chain.txt').read_text().splitlines()
  assert events['Rule']==6 and 1<float(chain[0].split()[1])<1.25 and chain[1:]==['summer 1.25','spring 1']
  e['chain']=chain
  rows=[line.split() for line in (out/'stroke.txt').read_text().splitlines()]
  assert len(rows)==16 and all(r[4]=='True' for r in rows)
  for k,sign in [('104',1),('105',-1)]:
   group=[r for r in rows if r[0]==k]
   assert len(group)==8 and sum(r[5]=='Rule' for r in group)==1 and abs(float(group[-1][3])-float(group[0][3])-sign*.18)<.001
  assert abs(float(rows[7][3])-float(rows[8][3]))<.001
  e['sweep']=[list(map(int,l.split())) for l in (out/'palm.txt').read_text().splitlines()]
  assert len(e['sweep'])==6 and all(a<b==c==h+1 for h,s,a,b,c in e['sweep'])
  for item in ['palm.txt','stroke.txt']:shutil.copyfile(out/item,base/(key+'-'+item))
  shutil.copyfile(out/'chain.txt',base/(key+'-chain.txt'))
  early=(out/'early.txt').read_text().splitlines()
  print(early)
  assert [l.split()[0] for l in early]==['start','cast','leaves','undo']
  assert .5<float(early[0].split()[1])<float(early[1].split()[1])<.75
  assert early[2]=='leaves 0' and float(early[3].split()[1])==.75 and float(early[3].split()[2])<.03
  for name in shots:shutil.copyfile(out/(name+'.png'),base/(key+'-'+name+'.png'))
  for name in ['route.txt','early.txt','gesture-timing.txt','result.txt','winter-gust.txt','foliage.txt','gust-motion.txt']:
   shutil.copyfile(out/name,base/(key+'-'+name))
  e['early']=early














 e[key]=dict(serviceInputs=service['inputs'],maxGapMs=max(b['timestamp']-a['timestamp'] for a,b in zip(packets,packets[1:])),serviceMinFreeGiB=min(r['freeRAMGiB'] for r in service['samples']),replies=int(n),instance=identity,actionsIncludingSetup=events,inputs=len(files),restored=len(staged),minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']),shots=shots,hashes={p.name:sha(p) for p in [out/'live.jsonl',lab/'service-resources.json',lab/'service.log',base/'TreeLive.cs.txt',log/'resources.json',log/'unity.log',lab/'source-input.json',base/('willow.cs' if variant=='willow' else 'winter.cs'),out/'synthetic-events.csv',*out.glob('*.txt'),*out.glob('*.png')]})
 print(variant,n,e[key]['minFreeGiB'],events)


before=read(base.parent/'android-lake-repeat-20261221/before.json')
assert len(before)==1840 and all(sha(project/k)==v.lower() for k,v in before.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(before)
from PIL import Image
import numpy as np
def counts(p):
 a=np.asarray(Image.open(p).convert('RGB'),dtype=np.int16)
 assert a.shape==(800,800,3)
 r,g,b=a[:550].transpose(2,0,1)
 return int(((r>100)&(r-g>40)&(g>b+15)).sum()),int(((b>100)&(b-r>22)&(g>r+15)).sum())
before=counts(base.parent/'winter-undo-20261221/season3-06-winter.png')
after=counts(out/'06-winter.png')
assert before[0]>4000 and before[1]<100 and after[0]<100 and after[1]>4000
e['winterOrangeCoolPixels']=[before,after]
print(before,after)
projection=(out/'projection.txt').read_text().splitlines()
assert [l.split()[0] for l in projection]==['spring','chain-autumn','chain-summer']
e['projection']=projection
shutil.copyfile(out/'projection.txt',base/(key+'-projection.txt'))
for tag in ['chain-autumn','chain-summer']:
 for prefix in ['','main-']:
  name=prefix+tag+'.png'
  a=np.asarray(Image.open(out/name).convert('RGB'),dtype=np.int16)
  r,g,b=a.transpose(2,0,1)
  menu=int(((r==24)&(g==41)&(b==58)).sum())
  blue=int(((r<40)&(g>30)&(g<54)&(b>45)&(b<76)&(b-r>24)).sum())
  e[name]=blue
  if prefix:
   assert blue>40000 and ((r>180)&(g>180)&(b<50)).sum()>500
   shutil.copyfile(out/name,base/(key+'-'+name))
  else:assert blue<200
(base/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
