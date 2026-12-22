from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/discovery-ui-e7b5a98d')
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
changes={'Assets/Scripts/MagicMR/ParkController.cs': '8845e88c06d01956b2e426d99e5833ed0437f4fcc3c09000e040b047f5612224', 'Assets/Scripts/Perception/ParkStereoReceiver.cs': '23f0ae75fa6c585d32c5e62b094d683311bdacb12340f1df17e24bb6773799af', 'Assets/Scripts/Perception/DiscoverySelection.cs': 'b42c7a96ac2514e529eab6ab597ae2cc7318b1f3b42b38460b13c1131c099e15', 'Assets/Scripts/Perception/ParkSharedInterface.cs': '1954a87404dd08f3a42fe29378cc42e3c5988c0f9a133de7702c6e8783b4d7ff'}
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
assert svc['replayScript']==sha(d/'server.py')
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
source=read(d.parent/'discovery-lock-0507415a'/'frames.json')[6:8]
sent=[s.split() for s in (r/'service.log').read_text().splitlines() if s[:1].isdigit()]
assert len(sent)==len(responses) and len(set(s[2] for s in sent))==1
for i,f in enumerate(responses):
 assert f==dict(source[i%2]['reply'],frame_id=i+1,timestamp=int(sent[i][1]))
 assert int(sent[i][0])==i+1
 if i:assert responses[i-1]['timestamp']<f['timestamp']
ordered=[tuple(x['instance_id'] for x in sorted(responses[1]['detections'],key=lambda b:b['centerX']))]
selected=ordered[0][1]
ids={selected}
assert 'Choose 2 '+selected in trace
assert 'Selected original detector instance '+selected+' by synthetic point/pinch after three stereo observations.' in trace
assert 'previous playback and calibration cleared' in trace
assert 'Point flower retained 2048 points and one material' in trace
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
assert len(pairs)==len(responses)
assert [int(t[0]) for t in times]==list(range(4,len(responses)+1,2))
for f,p in zip(responses,pairs):
 assert int(p[1])==f['frame_id'] and int(p[2])==f['timestamp'] and p[3]=='1'
 if int(p[1])>=3:
  assert p[5].startswith('DISCOVERY: waiting for selected model' if int(p[1])%2 else 'TRANSLATION_ONLY')
for f,p,t in zip(responses[3::2],pairs[3::2],times):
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
assert [int(x[1]) for x in motion]==list(range(9,len(responses)+1))
assert all(x[2]==selected and 0<=float(x[3])<.18 for x in motion)
maxMotion=max(float(x[3]) for x in motion)
assert maxMotion<.01
expiry=trace.index('Withheld replies; tracked plant expired.')
recovery=trace.index('Restored Plant '+selected)
lost=[int(x[1]) for x in motion if x[4]=='False']
window=[l.split() for l in trace[expiry:recovery].splitlines() if l.startswith('Actor ')]
assert [int(x[3]) for x in window]==[0,1,1,2,2,3] and window[-1][4]=='True'
assert lost==[int(x[1]) for x in window[:-1]]==list(range(161,166))
assert len([i for i in lost if i%2==0])==2
assert [int(x.split()[1]) for x in trace.splitlines() if x.startswith('Roster ')]==list(range(3,len(responses)+1))
actors=[x.split() for x in trace.splitlines() if x.startswith('Actor ')]
assert len(actors)==len(responses)-3
for i,row in enumerate(actors,4):
 assert int(row[1])==i and row[2]==selected
 assert row[4]==row[6]==str(i>=8 and i not in lost)
 assert row[5]==str(i>8)
shutil.copyfile(path,d/path.name)
e=dict(maxShiftMetres=maxMotion,untrackedRecoveryFrames=lost,fixtureJPEG=sent[0][2],observationsOver300ms=late,orderedIds=ordered[0],actions=actions,loggedHandSamples=len(gaps),maxLoggedHandGap=max(gaps),parent=parent,scope='Unity discovery TCP replay of two recorded PC replies, synthetic hands and fixed pose, no live YOLO or PICO',replyMsMinMedianP95Max=stats(1),observeMsMinMedianP95Max=stats(2),checked=res['checkedAtUtc'],launcher=sha(d/'launcher.ps1.txt'),sources={x['path']:x['sha256'] for x in rows if x['path'] in (*changes,editor) or x['path'].endswith('/StereoPatchMatcher.cs')},baseAndroid=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),replay=svc['replayScript'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
