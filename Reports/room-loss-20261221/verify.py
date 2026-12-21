from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/room-loss-20261221')
mode=sys.argv[1]
assert mode in ('room','plant')
plant=mode=='plant'
a=P('Reports/android-lake-light-20261221')
run=d.name+'-'+mode+('-'+sys.argv[2])
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123' if plant else 'Reports/bridge-room-chain-20261122')/run
parent='bf3109c46d70e065b5f7bd661284091e463419f2'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
src=read(r/'source-input.json')
binding=d.parent/('bridge-live-plant-20261123-v2' if plant else 'room-passthrough-20261123-v2')/'editor-input.json'
assert sha(binding)==src['replayBinding'].lower()
for f in read(binding)['fixtureFiles']:
 assert sha(project/'.codex-tmp'/('park-'+mode+'-chain-fixture')/f['path'])==f['sha256'].lower()
rows=src['payloadFiles']
assert len(rows)==1864 and len({x['path'] for x in rows})==1864
expected=rows[:1858]
assert [x['path'] for x in expected]==[x['path'] for x in read(a/'candidate-input.json')['payloadFiles']]
shader='Assets/MagicMR/NaturalJellyfish.shader'
edit='Assets/Scripts/MagicMR/TabletopGestureRules.cs'
assert sha(P(edit))=='236e2c2b6ceac8f9c2d8cd5a54902ed5900b1b5c88fe485fab5b4cfc6c6df263'
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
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
original=read(a/'candidate-input.json')['payloadFiles']
assert [x['path'] for x,y in zip(expected,original) if x!=y]==sorted(['Assets/Scripts/Perception/ParkStereoReceiver.cs','Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs'])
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
names=['loss-active','loss-cleared','loss-recast']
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
markers+=['All 2048 rendered particles regrouped','Withheld replies; tracked plant expired','Fresh B restarted voice'] if plant else ['All four effects coexisted','cleared active hand, plane and four effects; old reply recognition only','Fresh A changed','B still required wall placement']
for marker in markers:assert marker in trace,marker
actions=[line.split()[1] for line in trace.splitlines() if line.startswith('Accepted ')]
A,B,C,D='Appearance','Agency','Rule','Deconstruction'
assert actions==[A,B,C,D,A],actions
states=[l for l in trace.splitlines() if l.startswith('NewXR ')]
assert states==[f'NewXR {i} tracked={i==3}' for i in range(4)],states
print(states)
for n in names+['trace','result']:
 p=out/(n+('.png' if n in names else '.txt'))
 shutil.copyfile(p,d/p.name)
e=dict(parent=parent,run=run,actions=actions,responses=len(responses),target=ordered[0],states=states,restored=len(base),test=tested,receiver=blob('Assets/Scripts/Perception/ParkStereoReceiver.cs'),capture=blob('Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs'),service=svc['inputs'],minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),scope='Live CPU inference, fixed photo and stereo fixture, simulated XR loss and hands, no headset',hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
