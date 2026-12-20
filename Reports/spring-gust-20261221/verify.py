from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/spring-gust-20261221')
e={'parent':'15a49bdc306250f17089f6730fd83197da760150'}
import subprocess,sys
parent=e['parent']
actor='Assets/Scripts/MagicMR/ParkActor.cs'
old=read(base.parent/'pet-echo-20261221/checks.json')
subprocess.run([sys.executable,base.parent/'android-rain-20261221/verify_inputs.py',old['parent']],check=True)
assert subprocess.check_output(['git','diff','--name-only',old['parent'],parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines()==[actor]
assert hashlib.sha256(subprocess.check_output(['git','show',parent+':'+actor])).hexdigest()==old['actor']
e['actor']=sha(P(actor))
other=Image.new("RGB",(960,640))
sheet=Image.new('RGB',(1200,800))
for variant,trial in [('season',2),('season',3),('willow',3)]:
 key=variant+str(trial)
 run=base.name+'-'+variant+'-v'+str(trial)
 lab=base/run
 project=P('D:/MagicMRSourceCandidate/20261120')
 out=project/('.codex-tmp/miti360-hci-'+variant+'-'+run)
 log=P('Reports/public-tree-miti360-hci-20261122')/run
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 src=read(lab/'source-input.json')
 files={r['path']:r['sha256'] for r in src['payloadFiles']}
 original=read(P('Reports/android-rain-20261221/candidate-input.json'))
 diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
 print(diff)
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs',actor]
 assert files[actor]==(old['actor'] if trial==2 else e['actor'])
 assert src['replayBinding'].lower()==sha(log.parent/'staging-season-willow/fixture.json')
 staged=read(lab/'staged-delta.json')
 for f in staged:
  p=project/f['path']
  assert (sha(p) if p.exists() else None)==f['oldSha256']
 assert files["Assets/Editor/HciSeasonTreeChecks.cs"]==sha(base/"winter.cs")
 for name in ['Miti360TreeHciReplay.cs','Miti360TreeHciReplay.cs.meta']:
  assert files['Assets/Editor/'+name]==sha(P('Reports/gust-20261218')/name)
 
 route=(out/'route.txt').read_text().splitlines()
 assert len(route)==2 and route[0].startswith('Assets/Scenes/BridgeStereoFusion.unity') and route[1].startswith('Assets/Scenes/ParkTree.unity')
 trace=(out/'public-picf-chain.txt').read_text()
 n,identity=re.search(r'acceptedReplies=(\d+) stableSelectedId=(\S+) repeatedStereoPair=True',trace).groups()
 assert [int(x) for x in re.findall(r'^frame=(\d+)',trace,re.M)]==list(range(1,int(n)+1))
 assert 'frame=5 status=NO_TARGET tracked=False' in trace and 'tracked=True' in re.search(r'frame=8 .*',trace)[0]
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
  assert lines==['summer-gust petals=0 leaves=24']+[name+(' petals=0 leaves=24' if trial==2 else ' petals=16 leaves=8') for name in shots]
  for i,name in enumerate(shots):
   shot=Image.open(out/(name+'.png')).convert('RGB')
   assert shot.size==(800,800)
   sheet.paste(shot.resize((400,400),Image.Resampling.LANCZOS),(i*400,400*(trial-2)))
  shutil.copyfile(out/'foliage.txt',base/(key+'-foliage.txt'))
  shots+=['summer-gust','fall-14','winter-gust']
 else:shots=['01-dark','02-lash-motion','04-scar-detail','07-treasure-detail']
 assert all((out/(name+'.png')).exists() for name in shots)
 if trial==3:
  for i,name in enumerate(shots[-3:]):
   other.paste(Image.open(out/(name+'.png')).convert('RGB').resize((320,320),Image.Resampling.LANCZOS),(i*320,320*int(variant=='willow')))
  for name in ['route.txt','public-picf-chain.txt','gesture-timing.txt','result.txt']:
   shutil.copyfile(out/name,base/(key+'-'+name))
 e[key]=dict(replies=int(n),instance=identity,actionsIncludingSetup=events,inputs=len(files),restored=len(staged),minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']),shots=shots,hashes={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',lab/'source-input.json',base/'winter.cs',out/'synthetic-events.csv',*out.glob('*.txt'),*out.glob('*.png')]})
 print(variant,n,e[key]['minFreeGiB'],events)
other.save(base/'regression.png')
sheet.save(base/'comparison.png')
before=read(base.parent/'android-rain-20261221/before.json')
assert len(before)==1840 and all(sha(project/k)==v.lower() for k,v in before.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(before)
(base/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
