from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/room-warm-20261221')
a=P('Reports/android-tips-20261221')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-room-chain-20261122')/run
parent='0945cdb9ed2cc10b25fb373281e6a6f6dcaa758a'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
pkg=read(a/'acceptance.json')
baseCommit=pkg['source']
assert sha(a/'acceptance.json')=='37e265fd799e7995971d369c1c2ea464de5660625c8fddea316a16083e335a0d'
assert sha(a/(a.name+'-r2')/'AllScenesValidation.apk')==pkg['sha256']
assert not subprocess.check_output(['git','diff','--name-only',baseCommit,parent,'--','Assets','Packages','ProjectSettings'])
subprocess.run([sys.executable,str(a/'verify_inputs.py'),baseCommit],stdout=subprocess.DEVNULL,check=True)
src=read(r/'source-input.json')
rows=src['payloadFiles']
prior=read(a/'candidate-input.json')['payloadFiles']
receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
editor='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
assert len(rows)==1866 and len(prior)==1860
transfer='Assets/Scripts/MagicMR/RoomPhotoTransfer.cs'
assert rows[:1860]==prior
assert {x['path'] for x in rows[1860:]}=={'Assets/Editor/'+name+ext for name in ['CalibratedParkReplayChecks','CalibratedRoomMagicChainChecks','CalibratedRoomMagicVariants'] for ext in ['.cs','.cs.meta']}
for x in rows[1860:]:assert blob(x['path'])==x['sha256']
base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
changes=['scene_router.py','test_scene_router.py','tcp_server.py']
cold=read(d.parent/'room-tips-20261221/checks.json')
assert set(cold['inputs'])==set(svc['inputs'])
assert sorted(k for k,v in svc['inputs'].items() if cold['inputs'][k]!=v)==sorted(changes)
for k,v in svc['inputs'].items():
 name='object-detection-demo/'+k
 assert (sha(P(name)) if k in changes else blob(name))==v
stage=P('D:/MagicMRSourceCandidate')/d.name
tests=stage/('tests-'+run+'.txt')
assert sha(tests)==svc['testLogSha256'] and 'Ran 9 tests' in tests.read_text() and tests.read_text().strip().endswith('OK')
service=(r/'service.log').read_text(errors='replace')
token='Prewarmed room sha256='+svc['inputs']['yolov8n.pt']+' elapsed_ms='
assert service.index(token)<service.index('TCP server listening')
warmMs=float(service.split(token)[1].split()[0])
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
out=project/'.codex-tmp'/('bridge-room-chain-checks-'+run)
fixture=d.parent/'room-passthrough-20261123-v2'/'editor-input.json'
assert sha(fixture)==src['replayBinding'].lower()
for file in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-room-chain-fixture'/file['path'])==file['sha256'].lower()
assert res['launcherSha256'].lower()==sha(d.parent/'room-pair-live-20261221/launcher.ps1.txt')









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
assert len(pairs)==len(responses)==len(times)
assert 'after three stereo observations.' in trace
assert trace.index('Pair 3 ')<trace.index('Selected original detector instance')<trace.index('Pair 4 ')
assert 'public float maxAge=.3f;' in P(receiver).read_text()
for f,p,t in zip(responses,pairs,times,strict=True):
 assert int(p[1])==int(t[0])==f['frame_id'] and int(p[2])==f['timestamp']
 assert p[3]=='1' and p[5].startswith('TRANSLATION_ONLY') and 0<=float(p[4])<=.3,p
 assert abs(float(p[4])*1000-float(t[1]))<.15,(p,t)
def stats(i):
 v=sorted(float(t[i]) for t in times)
 return [v[0],v[len(v)//2],v[int(.95*len(v))],v[-1]]
for name in ['result.txt','trace.txt','room-main.png','recognized-room-effects.png','swan-lake-palm.png','swan-lake-release.png','swan-lake-wall.png','passthrough-idle.png']:
 shutil.copyfile(out/name,d/name)
views=[l.split() for l in trace.splitlines() if l.startswith('View view-3-')]
assert len(views)>=10
assert all(float(v[-2])>.99 and v[3]=='idle' for v in views)
lamp=[float(v[-1]) for v in views]
assert lamp==sorted(lamp) and lamp[0]==0 and lamp[-1]==1 and len(set(lamp))>=4
assert all(float(y[2])>float(x[2]) for x,y in zip(views,views[1:]))
assert re.search(r'RainView rain-expired.png -1.0000 0 ',trace)
for v in views:assert (out/v[1]).is_file()
for name in [views[0][1],min(views,key=lambda x:abs(float(x[-1])-.5))[1],views[-1][1],'rain-expired.png']:
 shutil.copyfile(out/name,d/name)
e=dict(prewarmMs=warmMs,firstReplyMs=float(times[0][1]),firstObserveMs=float(times[0][2]),previousColdMs=1000*float(cold["staleFrame"][4]),located=len(times),lampViews=views,run=run,parent=parent,scope='Repeated Playroom color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d.parent/'room-pair-live-20261221/launcher.ps1.txt'),sources={k:sha(P(k)) for k in (receiver,editor,transfer,'Assets/MagicMR/NaturalJellyfish.shader')},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
