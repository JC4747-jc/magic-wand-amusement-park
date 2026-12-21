from pathlib import Path as P
from PIL import Image,ImageChops
import hashlib,json,subprocess,shutil
d=P(__file__).parent
parent='61b4b214f820996f07cc4f742f9e01a785343aae'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,re
run=d.name+'-'+sys.argv[1]
b=d/run
prior=d.parent/'statue-calibrated-hci-20261123'
log=prior/run
s=read(b/'source-input.json')
project=P(s['candidateRoot'])
out=project/'.codex-tmp'/('statue-calibrated-hci-checks-'+run)
fix=project/'.codex-tmp/statue-calibrated-hci-fixture'
r=read(log/'resources.json')
assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(b/'source-input.json')
assert r['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
binding=read(prior/'input-v6.json')['fixtures']
assert len(binding)==6
for k,h in binding.items():assert sha(fix/k)==h
svc=read(b/'paced/service-resources.json')
assert svc['sourceBase']==parent and not svc['guardStops'] and svc['nativeExit']==0
assert sha(b/'paced/service.log')==svc['serviceLogSha256']
assert sha(P('D:/MagicMRSourceCandidate/pet-reselect-20261221-fixed')/('tests-'+run+'-paced.txt'))==svc['testLogSha256']
for k,v in svc['inputs'].items():
 assert hashlib.sha256(subprocess.check_output(['git','show',parent+':object-detection-demo/'+k])).hexdigest()==v,k
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
warm,*rows=[json.loads(l) for l in (out/'live.jsonl').read_text(encoding='utf-8-sig').splitlines()]
pairs=[l.split() for l in trace.splitlines() if l.startswith('Pair ')]
assert len(rows)==len(pairs)==203 and warm['frame_id']==1
fresh=[json.loads(l) for l in (b/'paced/inference.jsonl').read_text().splitlines()]
sent=[json.loads(l) for l in (b/'sent.jsonl').read_text().splitlines()]
assert len(fresh)==len(sent)==204 and len(set(entry[2] for entry in sent))==2
mapping={}
for actual,replayed,(n,t,key) in zip(fresh,[warm,*rows],sent):
 assert sha(b/(key+'.jpg'))==key and actual['frame_id']==n and actual['timestamp']==t
 for obj,old in zip(actual['detections'],replayed['detections']):
  assert mapping.setdefault(obj['instance_id'],old['instance_id'])==old['instance_id']
  obj['instance_id']=old['instance_id']
 assert actual==replayed,n
assert len(mapping)==len(set(mapping.values()))==3
ids=[rows[i]['detections'][0]['instance_id'] for i in [0,146]]
assert ids[0]!=ids[1]
source=read(prior/'picf-result.json')
ages=[]
for n,(x,pair) in enumerate(zip(rows,pairs),1):
 assert x['frame_id']==n+1 and x['status']=='OK' and x['scene']=='statue' and x['weights_sha256']==source['weights_sha256']
 assert list(map(int,pair[1:4]))==[n,n+1,x['timestamp']]
 if 113<=n<=115 or 132<=n<=146:assert not x['detections'] and pair[5]=='NO_TARGET'
 else:
  obj,=x['detections']
  assert obj['instance_id']==ids[int(n>146)] and obj['class']=='Statue' and obj['confidence']>=.5
  assert pair[5]=='TRANSLATION_ONLY:' and 0<=float(pair[4])<=.3
  ages.append(float(pair[4]))
inputs=s['payloadFiles']
assert len(inputs)==1862
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 assert [x['path'] for x in inputs[:1860]]==[x['path'] for x in read(d.parent/'android-pet-menu-20261222/candidate-input.json')['payloadFiles']]
 for item in inputs[:1860]:
  if item['path']=='Assets/Scripts/MagicMR/ParkActor.cs':
   assert item['sha256']==sha(d.parent/'statue-fit-20261222/Actor.cs.txt')
   continue
  proc.stdin.write((parent+':'+item['path']+'\n').encode())
  proc.stdin.flush()
  _,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==item['sha256'],item['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert inputs[-2]['sha256']==sha(d/('r2-Chain.cs.txt' if sys.argv[1]=='r2' else 'Chain.cs.txt'))
assert inputs[-1]['sha256']==sha(d/'test-meta.txt')
base=read(d.parent/'android-pet-menu-20261222/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
assert [l.split()[0] for l in trace.splitlines() if ' accepted, synthetic joints' in l]==['A','B','C','D','ReopenStory','RetainedCast','LongLoss','Recast','RecastStory','RepeatB']
assert [l.split(' on ')[1] for l in trace.splitlines() if l.startswith('Chapter ready')]==[k+': STATUE STORY  1 / 4' for k in ids]
for text in ['BridgeStereoFusion.Statue -> ParkStatue','short loss frame=113','short recovery','long loss frame=132','selected '+ids[1]]:assert text in trace
cut=re.search(r'Cut frame=132 progress=([0-9.]+) rise=([0-9.]+) stars=6',trace)
rebuilt=re.search(r'Rebuilt (-?\d+) (-?\d+) elapsed=([0-9.]+)',trace)
repeat=re.search(r'Repeat returned rise=([0-9.]+)',trace)
assert 'Garden radius=0.6000 confirmed=0.6000 offset=' in trace
assert cut and rebuilt and repeat and rebuilt[1]!=rebuilt[2]
assert 0.08<float(cut[1])<.52 and float(cut[2])>.025 and float(repeat[1])>.025
assert trace.index('Rest pose, no active stars')<rebuilt.start()<trace.index('RepeatB Agency accepted')<repeat.start()
if sys.argv[1] not in ('r1','r2'):
 first=float(re.search(r'B returned to tracked rest, hand rise ([0-9.]+)',trace)[1])
 assert abs(first-float(repeat[1]))<=.002
 assert re.findall(r'Neutral (\w+) hand=[0-9.-]+ scale=1.000',trace)==['B','LongLoss','RepeatB']
 assert 'Disposed while missing at 146' in trace and float(rebuilt[3])>=5
 assert 'at PICF frame 149' in trace
assert len(list(out.glob('*.png')))==13
for k in ['cut.png','repeat.png']:shutil.copyfile(out/k,d/k)
sheet=Image.new('RGB',(1140,620))
for i,k in enumerate(['A-cartoon','B-stretch','D-wish-garden','C-story','C-story-detail','C-recast-detail']):
 im=Image.open(out/(k+'.png')).convert('RGB')
 assert im.size==(760,620)
 sheet.paste(im.resize((380,310)),(380*(i%3),310*(i//3)))
 if i==4:chapter=im.crop((70,110,690,510))
 if i==5:
  after=im.crop((70,110,690,510))
  diff=ImageChops.difference(chapter,after)
  changed=sum(p!=(0,0,0) for p in diff.get_flattened_data())
  peak=max(x[1] for x in diff.getextrema())
  assert peak<=3
  def mask(img):return img.getchannel('R').point(lambda r:255 if r<100 else 0)
  assert mask(chapter).tobytes()==mask(after).tobytes()
  for y,z in [(0,90),(90,285),(285,400)]:assert mask(after).crop((0,y,620,z)).histogram()[255]>1000
sheet.save(d/'review.png')
for name in ['trace.txt','result.txt']:shutil.copyfile(out/name,d/name)
report=dict(mode='sequential archived replay and GPU re-inference',paired=204,mapping=mapping,garden=next(l for l in trace.splitlines() if l.startswith('Garden radius=')),checked=r['checkedAtUtc'],parent=parent,run=run,weight=rows[0]['weights_sha256'],frames=len(rows),ids=ids,fixtures=binding,minFree=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'live.jsonl',b/'paced/service-resources.json',b/'paced/service.log',d/'profiles.json',d/'split.py',d/'reinfer.py',d/'paced.py',d/'verify.py',b/'sent.jsonl',b/'paced/inference.jsonl',d.parent/'statue-fit-20261222/Actor.cs.txt',d/'run.ps1',*out.glob('*.png'),*out.glob('*.txt')]})
report.update(chain=sha(d/('r2-Chain.cs.txt' if sys.argv[1]=='r2' else 'Chain.cs.txt')),interruptProgress=float(cut[1]),interruptRise=float(cut[2]),repeatRise=float(repeat[1]),elapsedAfterMissing=float(rebuilt[3]),changedPixels=changed,peakChannelDifference=peak)
report.update(service=svc['inputs'],pictures=source['picture_source_sha256'],warmup=trace.splitlines()[1],positiveCount=len(ages),ageSeconds=[min(ages),max(ages)],serviceMinFree=min(x['freeRAMGiB'] for x in svc['samples']),serviceMaxRSS=max(x['serviceRSSMiB'] for x in svc['samples']))
print(report['minFree'],changed,peak)
(d/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
