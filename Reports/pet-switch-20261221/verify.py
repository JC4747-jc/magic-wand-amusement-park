import json,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
base={r['path']:r['sha256'] for r in read(d.parent/'android-tips-20261221/candidate-input.json')['payloadFiles']}
actor='Assets/Scripts/MagicMR/ParkActor.cs'
base[actor]=sha(Path(actor))
assert base[actor]=='9aa6ee90568177be0b1692ae00339d642a090ba40acbca17c0f2d5830b85d710'
out={}
for key in ['cat-occ736','dog-occ736']:
    species,variant=key.split('-')
    run=d/(d.name+'-'+key+'-r4')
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
    empty=[i for i,r in enumerate(rows) if not r['detections']]
    j=empty[0]
    assert empty==[j,j+1] and wire[j]==wire[j+1] and j>3 and len(rows)>j+7
    other="dog" if species=="cat" else "cat"
    previous=read(d.parent/'pet-resume-20261221/checks.json')
    assert wire[j+2:j+5]==previous[other+'-occ736']['firstFrames']
    orig=wire[:j]+wire[j+5:]
    assert all(h==previous[key]['firstFrames'][(i-1)%3] for i,h in enumerate(orig) if i)
    assert trace.count("Switch ")==5 and trace.count("NO_TARGET")==2
    alternate=[r['detections'][0] for r in rows[j+2:j+5]]
    assert all(x['class'].lower()==other and x['confidence']>=.5 for x in alternate)
    assert len({x['instance_id'] for x in alternate})==1
    assert all(r['frame_id']==i and r['status']=='OK' and r['weights_sha256']==svc['inputs'][variant+'.pt'] for i,r in enumerate(rows,1))
    hits=[x for r in rows[:j]+rows[j+5:] for x in r['detections']]
    if variant=='occ736':
        assert result.startswith('PASS:') and svc['nativeExit']==0 and 'Same ID recovered' in trace
        assert all(len(r['detections'])==1 for i,r in enumerate(rows) if i not in empty) and alternate[0]['instance_id']!=hits[0]['instance_id']
        assert all(x['class'].lower()==species and x['confidence']>=.5 for x in hits)
        assert len({x['instance_id'] for x in hits})==1
        (d/(key+'.png')).write_bytes((cap/'main-Recovered.png').read_bytes())
    else:assert result.startswith('FAIL:')
    (d/(key+'.txt')).write_text(result+'\n'+trace,encoding='utf8')
    scales=[float(line.split()[-1][:-1]) for line in trace.splitlines() if line.startswith("Recovered scale ")]
    assert "Confirmed recovery size 0.08505 from 0.20000" in trace and len(scales)>=2 and scales==sorted(scales) and scales[-1]==.2
    assert "Held fist and release ignored" in trace
    out[key]=dict(negative=svc["inputs"]["negative"],wireEmpty=wire[j],switchFrame=j+1,original=hits[0]["instance_id"],alternate=alternate[0]["instance_id"],scales=scales,actor=base[actor],result=result,replies=len(rows),firstFrames=wire[1:4],minConfidence=min(x['confidence'] for x in hits),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']),weight=svc['inputs'][variant+'.pt'],raw=str(cap),hashes={p.name:sha(p) for p in [raw,cap/'trace.txt',cap/'result.txt',run/'source-input.json',run/'service-resources.json',run/'service.log']})
    print(key,len(rows),out[key]['minConfidence'],result[:65])


assert out['cat-occ736']['wireEmpty']==out['dog-occ736']['wireEmpty']
run=d/(d.name+'-cat-occ736-r3')
cap=next(Path(read(run/'source-input.json')['candidateRoot'],'.codex-tmp').glob('*checks-'+run.name))
raw=cap/'live-picf-replies.jsonl'
r=json.loads(raw.read_text().splitlines()[-1])
assert r['detections'][0]['class']=='Cat' and r['weights_sha256']==out['cat-occ736']['weight']
out['sheepMisclassification']=dict(frame=r['frame_id'],hits=r['detections'],input=sha(run/'fixture/empty.jpg'),raw=sha(raw),result=(cap/'result.txt').read_text().splitlines()[0])
(d/'checks.json').write_text(json.dumps(out,indent=2)+chr(10))
