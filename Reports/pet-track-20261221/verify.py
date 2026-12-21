from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
actor="Assets/Scripts/MagicMR/ParkActor.cs"
base={i['path']:i['sha256'] for i in read(d.parent/'android-tips-20261221/candidate-input.json')['payloadFiles']}
out={}
for run in sorted(d.glob('*-r[123]')):
    key=run.name[len(d.name)+1:]
    species,model,rev=key.split('-')
    src=read(run/'source-input.json')
    actual={i['path']:i['sha256'] for i in src['payloadFiles']}
    expected=dict(base)
    if rev=='r3':expected[actor]=sha(Path(actor))
    assert all(actual[k]==v for k,v in expected.items())
    svc=read(run/'service-resources.json')
    assert not svc['guardStops'] and svc['serviceLogSha256']==sha(run/'service.log')
    cap=next(Path(src['candidateRoot'],'.codex-tmp').glob('*checks-'+run.name))
    result=(cap/'result.txt').read_text().splitlines()[0]
    trace=(cap/'trace.txt').read_text()
    replies=cap/'live-picf-replies.jsonl'
    rows=list(map(json.loads,replies.read_text().splitlines()))
    hits=[x for row in rows for x in row['detections'] if x['confidence']>=.5]
    assert all(row['status']=='OK' for row in rows)
    assert len({x['instance_id'] for x in hits})==1
    if rev=='r3':
        assert svc['nativeExit']==0 and result.startswith('PASS:') and 'minimum facing=' in trace
        assert len(hits)==len(rows) and all(x['class']=='Dog' for x in hits)
        (d/(key+'.png')).write_bytes((cap/'main-Deconstruction.png').read_bytes())
    else:assert result.startswith('FAIL:')
    (d/(key+'.txt')).write_text(result+'\n'+trace,encoding='utf8')
    out[key]=dict(result=result,replies=len(rows),hits=len(hits),classes=sorted(set(x['class'] for x in hits)),ids=sorted(set(x['instance_id'] for x in hits)),fixture=src['replayBinding'],weights=svc['inputs']['occ.pt' if model=='occ' else 'yolov8n.pt'],actor=actual[actor],minSampleFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']),raw=str(cap),hashes={str(f.name):sha(f) for f in [replies,cap/'result.txt',cap/'trace.txt',run/'source-input.json',run/'service-resources.json',run/'service.log']})
    print(key,len(rows),len(hits),result[:70])
assert len(out)==8
for species in ['cat','dog']:
    assert len({v['fixture'] for k,v in out.items() if k.startswith(species)})==1
(d/'checks.json').write_text(json.dumps(out,indent=2)+'\n')

