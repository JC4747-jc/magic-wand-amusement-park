from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/discovery-short-7a16cfe7')
a=P('Reports/android-buttons-0b89c666')
run=d.name+'-'+sys.argv[1]
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123')/run
parent='7a16cfe7eb8338e0553dc0bac533d1f1eb60d399'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
subprocess.run([sys.executable,str(a/'verify_inputs.py'),read(a/'acceptance.json')['source']],stdout=subprocess.DEVNULL,check=True)
src=read(r/'source-input.json')
rows=src['payloadFiles']
prior=read(a/'candidate-input.json')['payloadFiles']
receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
editor='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
assert len(rows)==1866 and len(prior)==1860
changes={k:blob(k) for k in ['Assets/Scripts/MagicMR/ParkController.cs', 'Assets/Scripts/Perception/DiscoverySelection.cs', 'Assets/Scripts/Perception/ParkSharedInterface.cs', 'Assets/Scripts/Perception/ParkStereoReceiver.cs']}




row,=[x for x in prior if x['path']=='Assets/Scripts/Perception/ParkSharedInterface.cs']
assert row['sha256']==hashlib.sha256(subprocess.check_output(['git','show',read(a/'acceptance.json')['source']+':'+row['path']])).hexdigest()
assert changes[row['path']]=='49e0f7008c215b25a972f7426361793a18cceb606d906e3eefe04c79bbb6d52d'
row['sha256']=changes[row['path']]
assert subprocess.check_output(['git','diff','--name-only',read(a/'acceptance.json')['source'],parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines()==[row['path']]
entry,=[x for x in prior if x['path']==receiver]
assert entry['sha256']==blob(receiver)
changes[receiver]=entry['sha256']='5c35b7b7ebac2ddb6a5cd015204672821e78e025cdc9e906b955f8c694973040'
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
isReplay='replayScript' in svc
assert svc['serviceLogSha256']==sha(r/'service.log')
if isReplay:
 assert svc['replayScript']==sha(d/'server.py')
 cpu=read(d.parent/'plant-status-547ea6c2'/'checks.json')
 assert sha(d.parent/'plant-status-547ea6c2'/'live-picf-replies.jsonl')==cpu['hashes']['live-picf-replies.jsonl']
 inputs=cpu['inputs']
else:
 inputs=svc['inputs']
 assert sha(P('D:/MagicMRSourceCandidate/plant-track-2b9216bb')/('tests-'+run+'.txt'))==svc['testLogSha256']
assert len(inputs)==14 and all(blob('object-detection-demo/'+k)==v for k,v in inputs.items())
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
assert res['launcherSha256']==sha(d/'launcher.ps1.txt')
out=project/'.codex-tmp'/('park-plant-chain-checks-'+run)
for name in ['result.txt','trace.txt','live-picf-replies.jsonl','new-pot.png','main-plant-0.png']:
 shutil.copyfile(out/name,d/name)
if isReplay:shutil.copyfile(r/'service.log',d/'packets.txt')
proof=dict(source=parent,run=run,mode='recorded' if isReplay else 'live',editor=sha(d/'Shift.cs.txt'),receiver=sha(P(receiver)),metadata=sha(r/'source-input.json'),service=sha(r/'service-resources.json'),resources=sha(log/'resources.json'),log=sha(log/'unity.log'),inputs=inputs,checked=res['checkedAtUtc'],minFree=min(x['freeRAMGiB'] for x in res['samples']+svc['samples']),hashes={p.name:sha(p) for p in out.iterdir() if p.is_file()})
(d/'verification.json').write_text(json.dumps(proof,indent=2))
