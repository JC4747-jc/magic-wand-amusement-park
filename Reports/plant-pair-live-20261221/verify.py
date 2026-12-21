from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/plant-pair-live-20261221')
a=P('Reports/android-binding-20261221')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123')/run
parent='78ea99a1781b3941121ea171e317071a318d613e'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
baseCommit='4d5c4cbe2bd2bb7c6ddaf1040441917b51f2d444'
assert subprocess.check_output(['git','diff','--name-only',baseCommit,parent,'--','Assets','Packages','ProjectSettings'],text=True).splitlines()==['Assets/Editor/CalibratedRoomMagicChainChecks.cs','Assets/Scripts/Perception/ParkStereoReceiver.cs']
subprocess.run([sys.executable,str(a/'verify_inputs.py'),baseCommit],stdout=subprocess.DEVNULL,check=True)
src=read(r/'source-input.json')
rows=src['payloadFiles']
prior=read(a/'candidate-input.json')['payloadFiles']
receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
editor='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
assert len(rows)==1866 and len(prior)==1860
assert [x['path'] for x,y in zip(rows,prior) if x!=y]==[receiver]
assert editor in [x['path'] for x in rows[1860:]]
for x in rows:
 k=x['path']
 if k in (receiver,editor):assert sha(P(k))==x['sha256']==blob(k)
 elif x in rows[1860:]:assert blob(k)==x['sha256']

base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
out=project/'.codex-tmp'/('park-plant-chain-checks-'+run)
fixture=d.parent/'bridge-live-plant-20261123-v2'/'editor-input.json'
assert sha(fixture)==src['replayBinding'].lower()
for file in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-plant-chain-fixture'/file['path'])==file['sha256'].lower()
assert res['launcherSha256'].lower()==sha(d.parent/'room-pair-live-20261221/launcher.ps1.txt')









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
 assert (f['width'],f['height'])==(640,480) and len(f['detections'])==(2 if plant else 1)
 assert all(t['class']==('PottedPlant' if plant else 'chair') for t in f['detections'])
 if i:assert responses[i-1]['timestamp']<f['timestamp']
 ids.add(max(f['detections'],key=lambda x:x['centerX'])['instance_id'])
assert len(ids)==1
ordered=[tuple(t['instance_id'] for t in sorted(f['detections'],key=lambda t:t['centerX'])) for f in responses]
assert len(set(ordered))==1 and len(set(ordered[0]))==len(ordered[0])
router=P('D:/MagicMRSourceCandidate/plant-main-live-20261218')/('tests-'+run+'.txt')
assert sha(router)==svc['testLogSha256'] and 'Ran 5 tests' in router.read_text() and router.read_text().strip().endswith('OK')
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
e=dict(orderedIds=ordered[0],actions=actions,loggedHandSamples=len(gaps),maxLoggedHandGap=max(gaps),parent=parent,scope='Repeated Plants color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d.parent/'room-pair-live-20261221/launcher.ps1.txt'),sources={k:sha(P(k)) for k in (receiver,editor)},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
