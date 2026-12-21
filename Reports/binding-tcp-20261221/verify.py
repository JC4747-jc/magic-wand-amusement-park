from pathlib import Path
import hashlib,json,re,sys
p=Path(__file__).resolve().parent
name=p.name+'-'+sys.argv[1]
d=p/name
stage=p/('stage-'+name)
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
read=lambda x:json.loads(x.read_text(encoding='utf-8-sig'))
a=read(d/'resources.json')
project=Path(a['candidateRoot'])
trace=project/'.codex-tmp'/('binding-tcp-'+name)/'trace.txt'
assert a['passed'] and a['exitCode']==0 and not a['guardStop'] and not a['changedAssets'] and not a['generatedAssets']
assert sha(p/'bounded.ps1')==a['launcherSha256']
manifest=stage/'source-input.json'
assert sha(manifest)==a['sourceMetadataSha256']
base=p.parent/'android-fronds-20261221'/'candidate-input.json'
assert sha(base)==read(manifest)['base'].lower()
items=lambda x:{i['path']:i['sha256'] for i in read(x)['payloadFiles']}
inputs=items(base)
r='Assets/Scripts/Perception/ParkStereoReceiver.cs'
inputs[r]=sha(Path(r))
for f in ('FrameBindingProbe.cs','FrameBindingProbe.cs.meta'):
    inputs['Assets/Editor/'+f]=sha(p/(f+'.txt'))
assert inputs==items(manifest)
assert inputs=={Path(x['path']).relative_to(project).as_posix():x['sha256'] for x in read(d/'source-inputs.json')}
delta=read(stage/'staged-delta.json')
for change in delta:
    path=project/change['path']
    assert (sha(path) if path.exists() else None)==change['oldSha256']
log=(d/'unity.log').read_text(errors='replace')
assert 'Initialize engine version: 6000.0.33f1' in log
assert not re.search(r'error CS\d+|Exception:|\[Bridge\] Read error',log)
times=re.findall(r'\[ParkDetection\] frame=(\d+) capture_to_reply_ms=([\d.]+) capture_to_observe_ms=([\d.]+)',log)
assert [i for i,_,_ in times]==['1','3','5']
assert all(0<float(x)<300 and float(y)>=float(x) for _,x,y in times)
lines=trace.read_text().splitlines()
assert len(lines)==5
for n,(line,expected) in enumerate(zip(lines,['TRANSLATION_ONLY','LOCATION_RESULT_STALE','TRANSLATION_ONLY','DETECTION_STALE','TRANSLATION_ONLY']),1):
    assert line.startswith(f'frame={n} ') and 'status='+expected in line and f'accepted={int(n!=4)} lines={6*n} ' in line
samples=a['samples']
proof=dict(source='ae6857ed3fe013acb402134e7eacc8c30a99c4b5',run=name,inputs=len(inputs),restored=len(delta),receiver=inputs[r],trace=lines,gateAndObserveMs=times,checked=a['checkedAtUtc'],exitCode=a['exitCode'],seconds=a['seconds'],sampledMinGiB=min(x['freeRAMGiB'] for x in samples),sampledMaxMiB=max(x['treeRSSMiB'] for x in samples),hashes={f.name:sha(f) for f in [manifest,base,trace,d/'source-inputs.json',d/'resources.json',d/'unity.log',p/'bounded.ps1',p/'run.ps1',p/'FrameBindingProbe.cs.txt']})
(p/'evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
print(proof['inputs'],proof['restored'],proof['sampledMinGiB'],proof['sampledMaxMiB'])