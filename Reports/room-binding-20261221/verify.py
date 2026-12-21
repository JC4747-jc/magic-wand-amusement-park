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
trace=project/'.codex-tmp'/('room-binding-'+name)/'trace.txt'
assert a['passed'] and a['exitCode']==0 and not a['guardStop'] and not a['changedAssets'] and not a['generatedAssets']
assert sha(p/'bounded.ps1')==a['launcherSha256']
manifest=stage/'source-input.json'
assert sha(manifest)==a['sourceMetadataSha256']
base=p.parent/'android-binding-20261221'/'candidate-input.json'
assert sha(base)==read(manifest)['base'].lower()
items=lambda x:{i['path']:i['sha256'] for i in read(x)['payloadFiles']}
itemsBase=items(base)
inputs=dict(itemsBase)
r='Assets/Scripts/Perception/ParkStereoReceiver.cs'
inputs[r]=sha(Path(r))
for f in ('RoomBindingProbe.cs','RoomBindingProbe.cs.meta'):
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
import subprocess,statistics
baseline=read(base.parent/'before.json')
assert {x.relative_to(project).as_posix():sha(x) for sub in ['Assets','Packages','ProjectSettings'] for x in (project/sub).rglob('*') if x.is_file()}==baseline
svc=read(d/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0
assert sha(d/'service.log')==svc['serviceLogSha256']
tests=Path('D:/MagicMRSourceCandidate/plant-main-live-20261218')/('tests-'+name+'.txt')
assert sha(tests)==svc['testLogSha256'] and 'Ran 5 tests' in tests.read_text() and tests.read_text().strip().endswith('OK')
for key,digest in svc['inputs'].items():
    b=subprocess.check_output(['git','show',svc['sourceBase']+':object-detection-demo/'+key])
    assert hashlib.sha256(b).hexdigest()==digest
for key,digest in svc['frames'].items():
    path=Path('.codex-tmp/park-public-calibrated-replay-v2-20261121/Playroom/left.png') if key=='left.png' else project/'.codex-tmp/park-room-chain-fixture'/key
    assert sha(path)==digest
for key in inputs:
    if key.startswith('Assets/Editor/RoomBindingProbe'): continue
    assert inputs[key]==itemsBase[key]
assert 'device=cpu' in (d/'service.log').read_text(errors='replace')
lines=trace.read_text().splitlines()
replies=trace.parent/'replies.jsonl'
rows=[json.loads(s) for s in replies.read_text().splitlines()]
assert len(rows)==len(lines)==18
evidence=[]
prev=0
for i,(line,f) in enumerate(zip(lines,rows),1):
    fid,ts,delay,age,accepted,tracked,pos,status=re.fullmatch(r'frame=(\d+) ts=(\d+) delay=(\d+) age=([\d.]+) accepted=(\d) tracked=(\d) xyz=\((.*?)\) status=(\w+).*',line).groups()
    assert int(fid)==i==f['frame_id'] and int(ts)==f['timestamp']>prev
    prev=int(ts)
    assert f['scene']=='room' and f['status']=='OK' and f['weights_sha256']==svc['inputs']['yolov8n.pt']
    assert (f['width'],f['height'])==(640,480)
    det,=f['detections']
    assert det['class_name']=='chair' and det['confidence']>=.5 and det['instance_id']
    assert int(delay)=={11:360,15:1900}.get(i,0)
    age=float(age)
    assert int(accepted)==int(age<=1.5)
    assert status==('TRANSLATION_ONLY' if age<=.3 else 'LOCATION_RESULT_STALE' if age<=1.5 else 'DETECTION_STALE')
    xyz=list(map(float,pos.split(',')))
    if age<=.3:assert 0.2<=xyz[2]<=3
    evidence.append(dict(frame=i,timestamp=int(ts),delayMs=int(delay),age=age,tracked=int(tracked),status=status,xyz=xyz,id=det['instance_id'],bbox=det['bbox'],confidence=det['confidence']))
assert len(set(x['id'] for x in evidence[:15]))==len(set(x['id'] for x in evidence[15:]))==1 and evidence[0]['id']!=evidence[-1]['id']
assert [x['tracked'] for x in evidence[9:]]==[1,0,0,0,1,0,0,0,1]
assert evidence[10]['status']=='LOCATION_RESULT_STALE' and evidence[14]['status']=='DETECTION_STALE'
warm=[round(x['age']*1000,2) for x in evidence[1:] if x['delayMs']==0]
world=[x['xyz'] for x in evidence if x['status']=='TRANSLATION_ONLY']
assert len(world)==len(re.findall(r'\[ParkDetection\] frame=',log))
proof=dict(parent=svc['sourceBase'],scope='Playroom stereo repeated; real CPU YOLO; simulated fixed pose, editor socket and controlled delays; no headset',run=name,inputs=svc['inputs'],frames=svc['frames'],android=read(base.parent/'acceptance.json')['sha256'],restored=len(read(base.parent/'before.json')),warmMedianMs=statistics.median(warm),warmRange=[min(warm),max(warm)],locations=len(world),minSampleGiB=min(x['freeRAMGiB'] for x in a['samples']+svc['samples']),hashes={x.name:sha(x) for x in [trace,replies,tests,d/'unity.log',d/'service.log',d/'service-resources.json',d/'resources.json',manifest,d/'source-inputs.json']},results=evidence)
(p/'evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
print(proof['warmMedianMs'],proof['warmRange'],proof['locations'],proof['minSampleGiB'])
