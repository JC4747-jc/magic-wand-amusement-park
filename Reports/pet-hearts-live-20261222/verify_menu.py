import json,hashlib,subprocess
from pathlib import Path
d=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
base={r['path']:r['sha256'] for r in read(d.parent/'android-reentry-20261222/candidate-input.json')['payloadFiles']}
actor='Assets/Scripts/MagicMR/ParkActor.cs'
base[actor]=sha(d/'PetActor.cs.txt')
assert base[actor]=='4c6825be3140929963595d5942ba5eeca05b2687187056e728c0f52fa3cdd7fe'
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--species', choices=['cat','dog'])
species_filter=parser.parse_args().species
out={}
for key in ([species_filter+'-occ736'] if species_filter else ['cat-occ736','dog-occ736']):
    species,variant=key.split('-')
    run=d/(d.name+'-'+key+'-r6')
    svc=read(run/'service-resources.json')
    src=read(run/'source-input.json')
    assert not svc['guardStops'] and svc['serviceLogSha256']==sha(run/'service.log')
    assert svc['inputs']['tap.py']==sha(d/'tap.py')
    assert base.items()<={r['path']:r['sha256'] for r in src['payloadFiles']}.items()
    cap=next(Path(src['candidateRoot'],'.codex-tmp').glob('*checks-'+run.name))
    result=(cap/'result.txt').read_text().splitlines()[0]
    trace=(cap/'trace.txt').read_text()
    wire=[s.split()[2] for s in (run/'service.log').read_text().splitlines() if s.startswith('wire ')]
    raw=cap/'live-picf-replies.jsonl'
    rows=list(map(json.loads,raw.read_text().splitlines()))
    assert len(wire)==len(rows) and wire[0]==wire[1]
    assert all(h==wire[1+(i-1)%3] for i,h in enumerate(wire) if i)
    assert all(r['frame_id']==i and r['status']=='OK' and r['weights_sha256']==svc['inputs'][variant+'.pt'] for i,r in enumerate(rows,1))
    hits=[x for r in rows for x in r['detections']]
    if variant=='occ736':
        assert result.startswith('PASS:') and svc['nativeExit']==0 and 'Same ID recovered' in trace
        assert all(len(r['detections'])==1 for r in rows)
        assert all(x['class'].lower()==species and x['confidence']>=.5 for x in hits)
        assert len({x['instance_id'] for x in hits})==1
        (d/('menu-'+key+'.png')).write_bytes((cap/'main-Deconstruction.png').read_bytes())
    else:assert result.startswith('FAIL:')
    (d/('menu-'+key+'.txt')).write_text(result+'\n'+trace,encoding='utf8')
    out[key]=dict(result=result,replies=len(rows),firstFrames=wire[1:4],minConfidence=min(x['confidence'] for x in hits),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']),weight=svc['inputs'][variant+'.pt'],raw=str(cap),hashes={p.name:sha(p) for p in [raw,cap/'trace.txt',cap/'result.txt',run/'source-input.json',run/'service-resources.json',run/'service.log']})
    print(key,len(rows),out[key]['minConfidence'],result[:65])
    old=d.parent/'pet-wire-20261221'
    prior=old/(old.name+'-'+key+'-r3')
    orig=read(prior/'source-input.json')
    assert src['replayBinding']==orig['replayBinding']
    assert wire[1:4]==read(old/'checks.json')[key]['firstFrames'] and len(set(wire))==3
    assert len(rows)>=4 and len(src['payloadFiles'])==1868
    assert [v['path'] for v in src['payloadFiles'][-8:] if v not in orig['payloadFiles']]==['Assets/Editor/PetLiveRecognitionMetric.cs']
    assert svc['sourceBase']=='8bef40525586b435066e5f91e9d1f0dc59b34df6'
    for name,h in svc['inputs'].items():
        if name not in ['dev-config','tap.py','occ736.pt']:
            assert hashlib.sha256(subprocess.check_output(['git','show',svc['sourceBase']+':object-detection-demo/'+name])).hexdigest()==h
    import re
    assert float(re.search(r'Menu clearance=([0-9.]+)px',trace)[1])>0
    assert float(re.search(r'Hearts at 1024px min=([0-9.]+),',trace)[1])>8
    assert 'Menu clearance=' in trace and 'overlaps=0.' in trace and '8 hearts, 16 echoes' in trace and 'Reset cleared' in trace
    assert 'fresh fist-open popped dream' in trace and 'refused interaction' in trace
    assert all('Recognized '+a in trace for a in ['Appearance','Agency','Rule','Deconstruction'])
    report=d.parent/('bridge-live-pet-dog-metric' if species=='dog' else 'bridge-live-pet-metric')/run.name/'resources.json'
    log=read(report)
    assert log['passed'] and not log['guardStop'] and not log['changedAssets'] and log['exitCode']==0
    assert log['launcherSha256']==sha(Path('Tools/run_room_magic_review_bounded.ps1'))
    out[key].update(utc=log['checkedAtUtc'],resources=sha(report),launcher=log['launcherSha256'],inputs=svc['inputs'],actor=base[actor],picture=sha(cap/'main-Deconstruction.png'),replay=src['replayBinding'])
fixture=Path(src['candidateRoot'])
before=read(d.parent/'android-reentry-20261222/before.json')
actual={p.relative_to(fixture).as_posix():sha(p) for name in ('Assets','Packages','ProjectSettings') for p in (fixture/name).rglob('*') if p.is_file()}
assert actual==before and len(before)==1840
failed=d/(d.name+'-dog-occ736-r3')
cap=next((fixture/'.codex-tmp').glob('*checks-'+failed.name))
assert 'Pet reward pool or primary heart count changed' in (cap/'result.txt').read_text()
out['initialFailure']={p.name:sha(p) for p in [cap/'result.txt',cap/'trace.txt',failed/'source-input.json',failed/'service-resources.json']}
(d/('menu-'+species_filter+'-checks.json' if species_filter else 'menu-checks.json')).write_bytes((json.dumps(out,indent=2)+'\n').encode())
