from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/room-hand-break-20261221')
mode=sys.argv[1]
assert mode in ('room','plant')
plant=mode=='plant'
a=P('Reports/android-petal-20261221')
run=d.name+'-'+mode+('-'+sys.argv[2])
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123' if plant else 'Reports/bridge-room-chain-20261122')/run
parent='3ba54bf4a917561fd3bc07a7a2bf402f418b90ab'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
src=read(r/'source-input.json')
binding=d.parent/('bridge-live-plant-20261123-v2' if plant else 'room-passthrough-20261123-v2')/'editor-input.json'
assert sha(binding)==src['replayBinding'].lower()
for f in read(binding)['fixtureFiles']:
 assert sha(project/'.codex-tmp'/('park-'+mode+'-chain-fixture')/f['path'])==f['sha256'].lower()
rows=src['payloadFiles']
expected=read(a/'candidate-input.json')['payloadFiles']
ui='Assets/Scripts/Perception/ParkSharedInterface.cs'
next(r for r in expected if r['path']==ui)['sha256']=blob(ui)
shader='Assets/MagicMR/NaturalJellyfish.shader'
next(r for r in expected if r['path']==shader)['sha256']=blob(shader)
actor='Assets/Scripts/MagicMR/ParkActor.cs'
next(x for x in expected if x['path']==actor)['sha256']=blob(actor)
lake='Assets/Scripts/MagicMR/RoomMagicVisual.cs'
next(x for x in expected if x['path']==lake)['sha256']=blob(lake)
assert len(rows)==1864 and rows[:1858]==expected
test='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
body=P(test).read_bytes()
tested=hashlib.sha256(body).hexdigest()
assert all((tested if x['path']==test else blob(x['path']))==x['sha256'] for x in rows[1858:])
assert not plant
apk=read(a/'acceptance.json')
assert sha(a/'android-petal-20261221-r9/AllScenesValidation.apk')==apk['sha256']
assert sha(a/'candidate-input.json')==apk['proof']['candidate-input.json']
assert apk['source']==read(a/'candidate-input.json')['gitHead']
subprocess.run([sys.executable,str(a/'verify_inputs.py'),'b292ab9ef7a01ebcb48d8487310acb8005eea8f1'],check=True,stdout=subprocess.DEVNULL)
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

out=project/'.codex-tmp'/(('park-plant-chain-checks-' if plant else 'bridge-room-chain-checks-')+run)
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
assert actions==['Appearance','Agency','Rule','Deconstruction']*2+['Agency','Agency','Rule','Deconstruction']*2+['Appearance'],actions
print(actions)
samples=list(dict.fromkeys(l for l in trace.splitlines() if l.startswith('LakeRepeat ')))
parts=[l.split() for l in samples]
assert len(parts)>16 and all(int(b[1])==int(a[1])+1 for a,b in zip(parts,parts[1:]))
assert list(dict.fromkeys(x[2] for x in parts))==['photo','gather','held','release']
assert max(float(x[3]) for x in parts)>1.7 and any(int(x[5])>0 for x in parts)
hidden=[float(x[3]) for x in parts if x[6]=='False']
assert not hidden and all(float(x[4])>.99 for x in parts)
stages=[l.split() for l in trace.splitlines() if l.startswith('Recast ')]
assert len(stages)==8 and all(x[3:5]==['1.000','1.000'] and int(x[5])==(0 if x[1]=='7' else 24) for x in stages)
events=[l.split() for l in trace.splitlines() if l.startswith(('HandBreak ','HandClear ','HandRecovered '))]
assert [e[0] for e in events]==['HandBreak','HandClear','HandRecovered']*2
assert [x for x in trace.splitlines() if x.startswith('LampMotes ')]==['LampMotes 0 6','LampMotes 1 6']
views={l.split()[1]:int(l.split()[3]) for l in trace.splitlines() if l.startswith('RainView break-')}
for k,phase in enumerate(['gather','release']):
 start,clear,end=events[k*3:k*3+3]
 assert start[1]==phase and int(start[3])>0 and int(start[4])<int(clear[2])<int(end[2])
 assert clear[1]==end[1]==str(k) and all(float(x)==0 for x in clear[3:])
 assert float(end[3])>float(events[2][3] if k else stages[-1][6])
 for key in [phase,'clear-'+str(k),'recovered-'+str(k)]:
  name='break-'+key+'.png'
  assert (views[name]==0 if key.startswith('clear') else views[name]>=16)
  assert sum(l.startswith('Sweet '+name+' ') for l in trace.splitlines())==(0 if key.startswith('clear') else 24)
  shutil.copyfile(out/name,d/(sys.argv[2]+'-'+name))
for name in ['result.txt','trace.txt']:shutil.copyfile(out/name,d/(sys.argv[2]+'-'+name))
e=dict(run=run,interruptions=events,views=views,frames=len(parts),hiddenFrames=len(hidden),lastHidden=max(hidden,default=None),lakeHash=next(x for x in rows if x["path"]==lake)["sha256"],orderedIds=ordered[0],maxLoggedHandGap=max(gaps,default=0),priorApk=apk["sha256"],parent=parent,scope='Repeated fixture color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',shaderHash=next(r for r in expected if r["path"]==shader)["sha256"],testHash=tested,actions=actions,inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/(sys.argv[2]+'-checks.json')).write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
