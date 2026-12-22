from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/plant-ghost-2b9216bb')
a=P('Reports/android-instance-20261222')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123')/run
parent='0c2f5f596f4f7503c87c87a3bd8f685eb664591e'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
subprocess.run([sys.executable,str(a/'verify_inputs.py'),parent],stdout=subprocess.DEVNULL,check=True)
src=read(r/'source-input.json')
rows=src['payloadFiles']
prior=read(a/'candidate-input.json')['payloadFiles']
receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
editor='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
assert len(rows)==1866 and len(prior)==1860
changes={'Assets/Scripts/MagicMR/ParkController.cs': '8845e88c06d01956b2e426d99e5833ed0437f4fcc3c09000e040b047f5612224', 'Assets/Scripts/Perception/ParkStereoReceiver.cs': '23f0ae75fa6c585d32c5e62b094d683311bdacb12340f1df17e24bb6773799af', 'Assets/Scripts/Perception/DiscoverySelection.cs': '304e2537dc35bf4d9dcf6694962be72e563c2e372e7a0628ffb12e191289cd9e'}
for x in prior:
 if x['path'] in changes:
  assert blob(x['path'])==x['sha256']
  x['sha256']=changes[x['path']]
assert rows[:1860]==prior
assert editor in [x['path'] for x in rows[1860:]]
for x in rows:
 k=x['path']
 if k==editor:assert sha(d/"Shift.cs.txt")==x["sha256"] and sha(P(k))==blob(k)
 elif k in changes:assert sha(P(k))==x['sha256']==changes[k]
 elif x in rows[1860:]:assert blob(k)==x['sha256']

base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
router=P("D:/MagicMRSourceCandidate/plant-track-2b9216bb")/('tests-'+run+'.txt')
assert sha(router)==svc['testLogSha256'] and b'\nOK' in router.read_bytes()
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
out=project/'.codex-tmp'/('park-plant-chain-checks-'+run)
fixture=d.parent/'bridge-live-plant-20261123-v2'/'editor-input.json'
assert sha(fixture)==src['replayBinding'].lower()
for file in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-plant-chain-fixture'/file['path'])==file['sha256'].lower()
assert res['launcherSha256'].lower()==sha(d/'launcher.ps1.txt')









trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
path=out/'live-picf-replies.jsonl'
responses=[json.loads(l) for l in path.read_text().splitlines()]
plant=True
mode='plant'
assert len(responses)>30
ids=set()
for i,f in enumerate(responses):
 assert f['frame_id']==i+1 and f['scene']==mode and f['status']=='OK' and f['weights_sha256']==svc['inputs']['yolov8n.pt']
 assert (f['width'],f['height'])==(640,480) and len(f['detections']) in (2,3)
 assert all(t['class']==('PottedPlant' if plant else 'chair') for t in f['detections'])
 if i:assert responses[i-1]['timestamp']<f['timestamp']
 ids.add(max(f['detections'],key=lambda x:x['centerX'])['instance_id'])
assert len(ids)==1
selected=next(iter(ids))
assert 'Selected original detector instance '+selected+' by synthetic point/pinch after three stereo observations.' in trace
assert 'previous playback and calibration cleared' in trace
assert 'Point flower retained 2048 points and one material' in trace
ordered=[]
extras=[]
for i,f in enumerate(responses):
 dx=4*min(i%10,10-i%10)
 boxes=f['detections']
 assert len(set(b['instance_id'] for b in boxes))==len(boxes)
 if len(boxes)==3:extras.append(i+1)
 pair=[]
 for cx in (325,458):
  b,=[t for t in boxes if abs(t['centerX']-cx-dx)<24]
  pair.append(b['instance_id'])
 ordered.append(tuple(pair))
assert len(extras)>=5,extras
assert len(set(ordered))==1 and len(set(ordered[0]))==len(ordered[0])
assert 'Ran 13 tests' in router.read_text()
gaps=[float(l.split()[3]) for l in trace.splitlines() if l.startswith('PlantGap ')]
assert gaps
for shape in ('cube','ring','flower'):
 assert shape+' paused, resumed and regrouped 2048 points.' in trace
print(ordered[0],max(gaps,default=0))
markers=['Restored '+mode.title()+' '+next(iter(ids))+' after 3 acknowledged replies']
markers+=['All 2048 rendered particles regrouped','Withheld replies; tracked plant expired','Fresh B restarted voice'] if plant else ['All four effects coexisted','production target timeout cleared A/B/C/D and manual plane','Fresh A changed','B still required wall placement']
for marker in markers:assert marker in trace,marker
actions=[line.split()[1] for line in trace.splitlines() if line.startswith('Accepted ')]
assert actions==['Appearance','Agency','Rule','Deconstruction']*(2 if plant else 1)+['Agency' if plant else 'Appearance'],actions
print(actions)
import re
unity=(log/'unity.log').read_text(encoding='utf8')
assert not re.search('Exception:|Read error|error CS',unity)
pairs=[l.split(maxsplit=5) for l in trace.splitlines() if l.startswith('Pair ')]
times=re.findall(r'\[ParkDetection\] frame=(\d+) capture_to_reply_ms=([\d.]+) capture_to_observe_ms=([\d.]+)',unity)
assert len(pairs)==len(times)==len(responses),(len(pairs),len(times),len(responses))
for f,p,t in zip(responses,pairs,times):
 assert int(p[1])==int(t[0])==f['frame_id'] and int(p[2])==f['timestamp']
 assert p[3]=='1' and p[5].startswith('TRANSLATION_ONLY') and 0<=float(p[4])<=.3,p
 assert abs(float(p[4])*1000-float(t[1]))<.15,(p,t)
def stats(i):
 v=sorted(float(t[i]) for t in times)
 return [v[0],v[len(v)//2],v[int(.95*len(v))],v[-1]]
for name in ['result.txt','trace.txt','main-plant-0.png','main-flower-0.png','scatter.png','return.png','flower-rest.png','voice-open.png']:
 shutil.copyfile(out/name,d/name)
assert all(float(t[2])>=float(t[1]) for t in times)
late=[dict(frame=int(n),replyMs=float(reply),observeMs=float(obs)) for n,reply,obs in times if float(obs)>300]
motion=[l.split() for l in trace.splitlines() if l.startswith('Motion ')]
assert [int(x[1]) for x in motion]==list(range(4,len(responses)+1))
assert all(x[2]==selected and 0<=float(x[3])<.18 for x in motion)
maxMotion=max(float(x[3]) for x in motion)
assert maxMotion>.01
expiry=trace.index('Withheld replies; tracked plant expired.')
recovery=trace.index('Restored Plant '+selected)
lost=[int(x[1]) for x in motion if x[4]=='False']
assert lost==[int(l.split()[1]) for l in trace[expiry:recovery].splitlines() if l.startswith('Motion ')][:2] and len(lost)==2
assert all(len(t['detections'])==3 for t in responses if (t['frame_id']-1)%10 in (3,7))
e=dict(maxShiftMetres=maxMotion,untrackedRecoveryFrames=lost,extraFrames=extras,observationsOver300ms=late,orderedIds=ordered[0],actions=actions,loggedHandSamples=len(gaps),maxLoggedHandGap=max(gaps),parent=parent,scope='Translated Plants RGB and stereo frames, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d/'launcher.ps1.txt'),sources={x['path']:x['sha256'] for x in rows if x['path'] in (*changes,editor) or x['path'].endswith('/StereoPatchMatcher.cs')},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
