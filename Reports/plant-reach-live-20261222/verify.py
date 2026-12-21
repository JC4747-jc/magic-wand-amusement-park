from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/plant-reach-live-20261222')
a=P('Reports/android-bloom-20261222')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123')/run
parent='79c5f09a4717a1fc395dfe1b5ba7ace69442a1e9'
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
ctrl='Assets/Scripts/MagicMR/PointFlowerMorph.cs'
overrides={'Assets/Scripts/MagicMR/ParkActor.cs': 'ReachActor.cs.txt', 'Assets/Scripts/MagicMR/ParkController.cs': 'ReachController.cs.txt', 'Assets/Scripts/MagicMR/PointFlowerMorph.cs': 'PointFlowerMorph.cs.txt', 'Assets/Scripts/Perception/ParkSharedInterface.cs': 'ParkSharedInterface.cs.txt'}
assert {x['path']:x['sha256'] for x,y in zip(rows,prior) if x!=y}=={k:sha(d/v) for k,v in overrides.items()}
assert all(x['path']==y['path'] for x,y in zip(rows,prior))
assert next(x['sha256'] for x in rows if x['path']==ctrl)==sha(d/'PointFlowerMorph.cs.txt')
assert editor in [x['path'] for x in rows[1860:]]
for x in rows:
 k=x['path']
 if k==editor:assert sha(d/'CalibratedRoomMagicChainChecks.cs.txt')==x['sha256']
 elif k==receiver:assert sha(P(k))==x['sha256']==blob(k)
 elif x in rows[1860:]:assert blob(k)==x['sha256']

base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
router=P("D:/MagicMRSourceCandidate/pet-reselect-20261221-fixed")/('tests-'+run+'.txt')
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
 assert (f['width'],f['height'])==(640,480) and len(f['detections'])==(2 if plant else 1)
 assert all(t['class']==('PottedPlant' if plant else 'chair') for t in f['detections'])
 if i:assert responses[i-1]['timestamp']<f['timestamp']
 ids.add(max(f['detections'],key=lambda x:x['centerX'])['instance_id'])
assert len(ids)==1
selected=next(iter(ids))
assert 'Selected original detector instance '+selected+' by synthetic point/pinch after three stereo observations.' in trace
assert 'Real plant follows detector anchor' in trace
assert 'previous playback and calibration cleared' in trace
assert 'Point flower retained 2048 points and one material' in trace
ordered=[tuple(t['instance_id'] for t in sorted(f['detections'],key=lambda t:t['centerX'])) for f in responses]
assert len(set(ordered))==1 and len(set(ordered[0]))==len(ordered[0])
assert 'Ran 9 tests' in router.read_text()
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
more=[json.loads(l) for l in (out/'reentry.jsonl').read_text().splitlines()]
assert len(more)==3
reTimes=times[-3:]
times=times[:-3]
assert len(pairs)==len(times)==len(responses),(len(pairs),len(times),len(responses))
for f,p,t in zip(responses,pairs,times):
 assert int(p[1])==int(t[0])==f['frame_id'] and int(p[2])==f['timestamp']
 assert p[3]=='1' and p[5].startswith('TRANSLATION_ONLY') and 0<=float(p[4])<=.3,p
 assert abs(float(p[4])*1000-float(t[1]))<.15,(p,t)
def stats(i):
 v=sorted(float(t[i]) for t in times)
 return [v[0],v[len(v)//2],v[int(.95*len(v))],v[-1]]
for name in ['result.txt','trace.txt','main-plant-0.png','main-flower-0.png','scatter.png','return.png','flower-rest.png','voice-open.png']:
 shutil.copyfile(out/name,d/(sys.argv[1]+'-'+name))
assert all(float(t[2])>=float(t[1]) for t in times)
late=[dict(frame=int(n),replyMs=float(reply),observeMs=float(obs)) for n,reply,obs in times if float(obs)>300]
assert svc['probeSha']==sha(d/('delay.py' if sys.argv[1]=='delay' else 'probe.py'))
logtext=(r/'service.log').read_text(encoding='utf8',errors='replace')
pre=re.findall(r'Prewarmed plant sha256=(\w+) elapsed_ms=([\d.]+)',logtext)
assert len(pre)==int(sys.argv[1] in ('warm','delay'))
if pre:assert pre[0][0]==svc['inputs']['yolov8n.pt']
rx=[l.split() for l in logtext.splitlines() if l.startswith('[rx]')]
tx=[l.split() for l in logtext.splitlines() if l.startswith('[tx]')]
tail=[]
assert len(rx)==len(tx)==len(responses)+3
priorStamp=responses[-1]['timestamp']
newIds=[]
for i,(f,x,y,t) in enumerate(zip(more,rx[-3:],tx[-3:],reTimes),1):
 assert f['frame_id']==int(x[1])==int(y[1])==int(t[0])==i
 assert f['timestamp']==int(x[2])==int(y[2])>priorStamp
 priorStamp=f['timestamp']
 assert f['weights_sha256']==svc['inputs']['yolov8n.pt'] and f['status']=='OK' and f['scene']=='plant'
 assert len(f['detections'])==2 and all(q['class']=='PottedPlant' for q in f['detections'])
 newIds.append(tuple(q['instance_id'] for q in sorted(f['detections'],key=lambda q:q['centerX'])))
 assert 0<=float(t[1])<=300 and float(t[2])>=float(t[1])
 marker=next(l for l in trace.splitlines() if l.startswith(f'Reentry {i} '))
 assert marker.split()[2:4]==[str(priorStamp),newIds[-1][1]] and marker.endswith(str(i==3))
 assert abs(float(marker.split()[4])*1000-float(t[1]))<.15
assert len(set(newIds))==1 and len(set(newIds[0]))==2 and not set(ordered[0]).intersection(newIds[0])
rx,tx=rx[:-3],tx[:-3]
assert f'Final plant reply acknowledged {len(responses)}.' in trace
assert 'Plant unload 1 released 2 actors and receiver.' in trace and 'Reentered Plant with unused hidden actor.' in trace
assert trace.rstrip().splitlines()[-2:]==['Reentry pinch selected and fitted fresh right pot.','Plant unload 3 released 2 actors and receiver.']
assert 'One inactive plant before the first request, no ID or selection.' in trace
assert 'Reused prepared plant '+responses[0]['detections'][0]['instance_id'] in trace
prep=re.findall(r'\[PlantPrepare\] elapsed_ms=([\d.]+)',unity)
assert len(prep)==2
for n in (1,2,3):assert f'Plant confirmation {n} visible={n==3}.' in trace
assert f'Awaiting final plant reply {len(responses)}, pending=' in trace
assert int(pairs[-1][1])==len(responses)
last=len(responses)
pending=re.findall(rf'^Awaiting final plant reply {last}, pending=(True|False)\.$',trace,re.M)
assert len(pending)==1
assert trace.index('Fresh B restarted voice')<trace.index('Awaiting final plant reply')<trace.index(f'Pair {last} ')<trace.index('Final plant reply acknowledged')
if sys.argv[1]=='delay':
 assert last>155
 assert all(float(y[4])-float(y[3])>=64 for y in tx[155:])
timings=d/(sys.argv[1]+'-frames.txt')
timings.write_bytes(('\n'.join(' '.join(x+y[3:]+list(t[1:])) for x,y,t in zip(rx,tx,times))+'\n').encode())
values=[]
for f,x,y,t in zip(responses,rx,tx,times):
 assert int(x[1])==int(y[1])==f['frame_id'] and int(x[2])==int(y[2])==f['timestamp']
 arrival,decode=map(float,x[3:])
 infer,worker,sent=map(float,y[3:])
 reply,obs=map(float,t[1:])
 assert 0<=infer<=worker and sent>=arrival and reply>=sent-2
 values.append([round(v,3) for v in (arrival,decode,infer,worker,sent,reply-sent,reply,obs-reply,obs)])
from statistics import median
metrics={k:dict(first=v[0],laterMedian=round(median(v[1:]),3)) for k,v in zip('stampToArrival decode routeAndInfer worker stampToSend remainder reply afterReply observe'.split(),zip(*values))}
print(metrics)
e=dict(reentryHash=sha(out/"reentry.jsonl"),reentryIds=newIds[0],reentryTimes=reTimes,preparationMs=list(map(float,prep)),pending=pending[0]=='True',frameHash=sha(timings),unverifiedTail=tail,ms=metrics,prewarmMs=float(pre[0][1]) if pre else None,probeSha=svc["probeSha"],observationsOver300ms=late,orderedIds=ordered[0],actions=actions,loggedHandSamples=len(gaps),maxLoggedHandGap=max(gaps),parent=parent,scope='Repeated Plants color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d/'launcher.ps1.txt'),sources={x['path']:x['sha256'] for x in rows if x['path'] in (receiver,editor,*overrides) or x['path'].endswith('/StereoPatchMatcher.cs')},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/(sys.argv[1]+'-checks.json')).write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
