from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/room-parallax-20261221')
mode=sys.argv[1]
assert mode in ('room','plant')
plant=mode=='plant'
a=P('Reports/android-statue-light-20261221')
run=d.name+'-'+mode+('-'+sys.argv[2])
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123' if plant else 'Reports/bridge-room-chain-20261122')/run
parent='1857d33bea40e0735de75d488beb9afd29c498b0'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
src=read(r/'source-input.json')
binding=d.parent/('bridge-live-plant-20261123-v2' if plant else 'room-passthrough-20261123-v2')/'editor-input.json'
assert sha(binding)==src['replayBinding'].lower()
for f in read(binding)['fixtureFiles']:
 assert sha(project/'.codex-tmp'/('park-'+mode+'-chain-fixture')/f['path'])==f['sha256'].lower()
baseline=sys.argv[2]=='r1'
lake='Assets/Resources/MagicMR/SwanLake.png.meta'
assert sha(d/'Before.meta.txt')==blob(lake)
if not baseline:
 assert (d/'Before.meta.txt').read_bytes().replace(b'filterMode: 1',b'filterMode: 2').replace(b'mipBias: 0',b'mipBias: -0.45')==P(lake).read_bytes()
transfer=P('Assets/Scripts/MagicMR/RoomPhotoTransfer.cs')
assert sha(transfer)==blob(transfer.as_posix())
rows=src['payloadFiles']
assert len(rows)==1864 and len({x['path'] for x in rows})==1864
expected=rows[:1858]
assert [x['path'] for x in expected]==[x['path'] for x in read(a/'candidate-input.json')['payloadFiles']]
shader='Assets/MagicMR/NaturalJellyfish.shader'
edit='Assets/Scripts/MagicMR/TabletopGestureRules.cs'
assert sha(P(edit))=='236e2c2b6ceac8f9c2d8cd5a54902ed5900b1b5c88fe485fab5b4cfc6c6df263'
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
  if not baseline and x['path']==lake:
   assert x['sha256']==sha(P(x['path']))
   continue
  if x['path']=='Assets/Scripts/MagicMR/ParkController.cs':
   assert x['sha256']==sha(P(x['path']))==read(d.parent/'bridge-fist-pinch-20261221/evidence.json')['controller']
  proc.stdin.write((parent+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
test='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
body=(d/'Side.cs.txt').read_bytes()
tested=hashlib.sha256(body).hexdigest()
assert all((tested if x['path']==test else blob(x['path']))==x['sha256'] for x in rows[1858:])
pigment=read(d.parent/'lake-clear-20261221/evidence.json')['changes']
assert all(blob(k)==v for k,v in pigment.items())
original=read(a/'candidate-input.json')['payloadFiles']
assert [x['path'] for x,y in zip(expected,original) if x!=y]==sorted(['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs']+([] if baseline else [lake]))
apk=read(a/'acceptance.json')
assert apk['source']=='9bcaebbc673b9ec1637e0582e08263be9b04e640' and sha(a/'candidate-input.json')==apk['proof']['candidate-input.json']
assert blob(test)==sha(P(test))
assert sha(a/(a.name+'-r14/AllScenesValidation.apk'))==apk['sha256']
base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')==('26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172' if plant else '53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694')
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
from PIL import Image
out=project/'.codex-tmp'/(('park-plant-chain-checks-' if plant else 'bridge-room-chain-checks-')+run)
names=sorted(x.stem for x in out.glob('*.png')) if plant else ['swan-lake-palm','swan-lake-release','passthrough-idle','swan-lake-left','swan-lake-wall','swan-lake-right','room-main','recognized-room-effects']
if plant:names=['main-plant-0','voice-open','main-plant-3','main-flower-0','main-flower-3','scatter','return','cube-rest','ring-rest','flower-rest','point-flower-brush-active','point-flower-brush-rest']
assert len(names)>=6
sheet=Image.new('RGB',(1020,320*((len(names)+2)//3)))
for i,n in enumerate(names):
 im=Image.open(out/(n+'.png')).convert('RGBA')
 print(n,im.size,im.getchannel('A').getbbox())
 im.thumbnail((340,320))
 sheet.paste(im.convert('RGB'),(340*(i%3)+(340-im.width)//2,320*(i//3)))
sheet.save(d/(mode+'-'+sys.argv[2]+'.png'))
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
path=out/'live-picf-replies.jsonl'
responses=[json.loads(l) for l in path.read_text().splitlines()]
assert len(responses)>30
ids=set()
for i,f in enumerate(responses):
 assert f['frame_id']==i+1 and f['scene']==mode and f['status']=='OK' and f['weights_sha256']==svc['inputs']['yolov8n.pt']
 assert (f['width'],f['height'])==(640,480) and len(f['detections'])==(2 if plant else 1)
 assert all(t['class']==('PottedPlant' if plant else 'chair') for t in f['detections'])
 if i:assert responses[i-1]['timestamp']<f['timestamp']
 ids.add(max(f['detections'],key=lambda x:x['centerX'])['instance_id'])
assert len(ids)==1
ordered=[tuple(t['instance_id'] for t in sorted(f['detections'],key=lambda t:t['centerX'])) for f in responses]
assert len(set(ordered))==1 and len(set(ordered[0]))==len(ordered[0])
router=P('D:/MagicMRSourceCandidate/plant-main-live-20261218')/('tests-'+run+'.txt')
assert sha(router)==svc['testLogSha256'] and 'Ran 5 tests' in router.read_text() and router.read_text().strip().endswith('OK')
gaps=[float(l.split()[4].rstrip('s')) for l in trace.splitlines() if l.startswith('Hand sample cadence gap ')]
print(ordered[0],max(gaps,default=0))
markers=['Restored '+mode.title()+' '+next(iter(ids))+' after 3 acknowledged replies']
markers+=['All 2048 rendered particles regrouped','Withheld replies; tracked plant expired','Fresh B restarted voice'] if plant else ['All four effects coexisted','production target timeout cleared A/B/C/D and manual plane','Fresh A changed','B still required wall placement']
for marker in markers:assert marker in trace,marker
actions=[line.split()[1] for line in trace.splitlines() if line.startswith('Accepted ')]
A,B,C,D='Appearance','Agency','Rule','Deconstruction'
record={}
if plant:
 assert actions==[A,B,C,D]*2+[B],actions
 def events(name):
  return [line.split()[1:] for line in trace.splitlines() if line.startswith(name+' ')]
 assert [b[0] for b in events('CaptureBatch')]==['cube','ring','flower','brush']
 assert all(b[1]=='True' for b in events('CaptureBatch'))
 brush,=events('BrushHand')
 assert int(brush[1])>int(brush[0]) and float(brush[2])>0 and 'restored=2048' in trace
 view,=events('PlantFirstView')
 peak=max(events('PlantGap'),key=lambda t:float(t[2]))
 record=dict(view=view,firstMax=max(float(t[2]) for t in events('PlantSample')),peak=peak,samples=len(events('PlantGap')))
 print(record)
else:
 # Initial ABCD, recast ABC and D after undo, interrupt B twice with fresh BCD, then A on reselection.
 assert actions==[A,B,C,D]*2+[B,B,C,D]*2+[A],actions
 def events(name):
  return [line.split()[1:] for line in trace.splitlines() if line.startswith(name+' ')]
 assert [int(t[0]) for t in events('Recast')]==list(range(1,9))
 assert [int(t[4]) for t in events('Recast')]==[24]*6+[0,24]
 assert [t[0] for t in events('HandBreak')]==['gather','release']
 assert events('LampMotes')==[['0','6'],['1','6']]
 assert len(events('HandClear'))==len(events('HandRecovered'))==2
 for i,(broken,clear,recovered) in enumerate(zip(events('HandBreak'),events('HandClear'),events('HandRecovered'))):
  assert int(broken[2])>0 and int(broken[3])<int(clear[1])<int(recovered[1])
  assert int(clear[0])==int(recovered[0])==i and all(float(v)==0 for v in clear[2:])
 assert 'Wall mesh left=-0.20000 right=0.20000 bottom=0.00000 clearance=0.00350' in trace.replace('bottom=-0.00000','bottom=0.00000')
if not plant:
 taps=events('TapProbe')
 assert [int(t[0]) for t in taps]==list(range(1,28))
 assert [float(t[2]) for t in taps]==[.08]*2+[.02]*18+[.08]+[.045]*5+[.056]
 assert [t[3] for t in taps]==['None']*26+['Appearance']
 times=[float(t[1]) for t in taps]
 assert all(0<b-a<=.15 for a,b in zip(times,times[1:]))
 assert times[20]-times[2]>=.5 and 0<times[26]-times[21]<.5
 assert 'two synthetic corner pinches' in trace
 record=dict(longHold=times[20]-times[2],quickTap=times[26]-times[21],maxGap=max(b-a for a,b in zip(times,times[1:])))
 print(record)
samples=[[float(x.split('=')[1]) for x in line.split()[1:]] for line in trace.splitlines() if line.startswith('Swipe seconds=')]
assert len(samples)==(14 if plant else 28) and all(abs(min(t,.174)-x)<.00001 for t,x in samples)
for i in range(0,len(samples),7):
 group=samples[i:i+7]
 assert group[0]==[0,0] and group[-1][1]==.174 and all(0<b[0]-a[0]<=.15 for a,b in zip(group,group[1:]))
print(actions)
for name in ['result.txt','trace.txt']+(['main-plant-0.png','point-flower-brush-active.png'] if plant else ['room-main.png','recognized-room-effects.png','swan-lake-left.png','swan-lake-wall.png','swan-lake-right.png']):shutil.copyfile(out/name,d/(mode+'-'+sys.argv[2]+'-'+name))
views=events('WashView')
assert [v[0] for v in views]==['recovered','left','right','above','level','sweep','below','overhead']
assert len(set(v[4] for v in views))==1
coverage={}
sheet=Image.new('RGB',(448*2,336*4))
for i,(name,yaw,pitch,facing,distance) in enumerate(views):
 path=out/('wash-'+name+'.png')
 with Image.open(path) as im:
  assert im.mode=='RGBA' and im.size==(448,336)
  a=im.getchannel('A')
  box=a.getbbox()
  assert box and min(box[:2])>1 and box[2]<446 and box[3]<334,(name,box)
  pixels=sum(a.histogram()[32:])
  assert pixels>4000,(name,pixels)
  coverage[name]=dict(yaw=float(yaw),pitch=float(pitch),cosine=float(facing),distance=float(distance),bbox=box,pixels=pixels)
  sheet.paste(im.convert('RGB'),(448*(i%2),336*(i//2)))
print({k:v['pixels'] for k,v in coverage.items()})
assert abs(coverage['left']['pixels']/coverage['right']['pixels']-1)<.12
assert coverage['overhead']['cosine']>.999
sheet.save(d/('views-'+sys.argv[2]+'.png'))
package=apk
e=dict(lakeMeta=next(x['sha256'] for x in expected if x['path']==lake),transfer=sha(transfer),actor=sha(P('Assets/Scripts/MagicMR/ParkActor.cs')),views=coverage,controller=sha(P('Assets/Scripts/MagicMR/ParkController.cs')),priorApk=package['sha256'],pigment=pigment,timing=record,baselineApk=apk["sha256"],gestureSource=sha(P(edit)),run=run,orderedIds=ordered[0],maxLoggedHandGap=max(gaps,default=0),parent=parent,scope='Repeated fixture color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',shaderHash=next(r for r in expected if r["path"]==shader)["sha256"],testHash=tested,actions=actions,inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/(mode+'-'+sys.argv[2]+'-checks.json')).write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
