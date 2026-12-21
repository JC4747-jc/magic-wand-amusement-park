from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/rain-stereo-7377ddd5')
a=P('Reports/android-statue-fit-20261222')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-room-chain-20261122')/run
parent='9ce0011f2c6e672fc7ca70cdd69e5f5c74849296'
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
candidate=d.parent/'rain-fit-7377ddd5/Actor.cs.txt'
assert sha(candidate)==blob(candidate.as_posix())
next(row for row in prior if row['path']=='Assets/Scripts/MagicMR/ParkActor.cs')['sha256']=sha(candidate)
assert rows[:1860]==prior
assert editor in [x['path'] for x in rows[1860:]]
for x in rows:
 k=x['path']
 if k in (receiver,editor):assert sha(P(k))==x['sha256']==blob(k)
 elif x in rows[1860:]:assert blob(k)==x['sha256']

base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
router=P("D:/MagicMRSourceCandidate/pet-reselect-20261221-fixed")/('tests-'+run+'.txt')
assert sha(router)==svc['testLogSha256'] and b'\nOK' in router.read_bytes()
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
out=project/'.codex-tmp'/('bridge-room-chain-checks-'+run)
fixture=d.parent/'room-passthrough-20261123-v2'/'editor-input.json'
assert sha(fixture)==src['replayBinding'].lower()
for file in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-room-chain-fixture'/file['path'])==file['sha256'].lower()
assert res['launcherSha256'].lower()==sha(d/'launcher.ps1.txt')









trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
path=out/'live-picf-replies.jsonl'
responses=[json.loads(l) for l in path.read_text().splitlines()]
assert len(responses)>=60
for i,f in enumerate(responses):
 assert f['frame_id']==i+1 and f['scene']=='room' and f['status']=='OK' and f['weights_sha256']==svc['inputs']['yolov8n.pt']
 assert (f['width'],f['height'])==(640,480) and len(f['detections'])==1 and f['detections'][0]['class']=='chair'
 if i:assert responses[i-1]['timestamp']<f['timestamp']
ids={f['detections'][0]['instance_id'] for f in responses}
assert len(ids)==1
for marker in ['All four effects coexisted','production target timeout cleared A/B/C/D and manual plane','Restored Room '+next(iter(ids))+' after 3 acknowledged replies','Fresh A changed','B still required wall placement']:
 assert marker in trace
assert [line.split()[1] for line in trace.splitlines() if line.startswith('Accepted ')]==['Appearance','Agency','Rule','Deconstruction']*2+['Agency','Agency','Rule','Deconstruction']*2+['Appearance']
import re
unity=(log/'unity.log').read_text(encoding='utf8')
assert not re.search('Exception:|Read error|error CS',unity)
pairs=[l.split(maxsplit=5) for l in trace.splitlines() if l.startswith('Pair ')]
times=re.findall(r'\[ParkDetection\] frame=(\d+) capture_to_reply_ms=([\d.]+) capture_to_observe_ms=([\d.]+)',unity)
assert len(pairs)==len(responses)
stale=[]
if '--audit-recovery' in sys.argv:
 assert len(times)==327 and len(pairs)==328
 first=pairs[0]
 assert int(first[1])==responses[0]['frame_id']==1 and int(first[2])==responses[0]['timestamp']
 assert first[3]=='1' and float(first[4])>.3 and first[5]=='LOCATION_RESULT_STALE: recognition only'
 stale=[dict(frame=1,replyMs=round(float(first[4])*1000,1),status=first[5])]
 pairs=pairs[1:]
assert len(pairs)==len(times)==len(responses)-len(stale)
all_responses=responses
responses=responses[len(stale):]
for f,p,t in zip(responses,pairs,times):
 assert int(p[1])==int(t[0])==f['frame_id'] and int(p[2])==f['timestamp']
 assert p[3]=='1' and p[5].startswith('TRANSLATION_ONLY') and 0<=float(p[4])<=.3,p
 assert abs(float(p[4])*1000-float(t[1]))<.15,(p,t)
def stats(i):
 v=sorted(float(t[i]) for t in times)
 return [v[0],v[len(v)//2],v[int(.95*len(v))],v[-1]]
for name in ['result.txt','trace.txt','room-main.png','recognized-room-effects.png','swan-lake-palm.png','swan-lake-release.png','swan-lake-wall.png','passthrough-idle.png']:
 shutil.copyfile(out/name,d/name)
e=dict(parent=parent,candidate=sha(candidate),scope='Repeated Playroom color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d/'launcher.ps1.txt'),sources={x['path']:x['sha256'] for x in rows if x['path'] in (receiver,editor) or x['path'].endswith('/StereoPatchMatcher.cs')},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(all_responses),located=len(times),stale=stale,allFramesLocated=not stale,identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses),e['replyMsMinMedianP95Max'],e['checked'])
