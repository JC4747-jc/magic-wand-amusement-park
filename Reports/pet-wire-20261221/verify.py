import json,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
base={r['path']:r['sha256'] for r in read(d.parent/'android-tips-20261221/candidate-input.json')['payloadFiles']}
actor='Assets/Scripts/MagicMR/ParkActor.cs'
base[actor]=sha(Path(actor))
assert base[actor]=='e214872e3021981325a6ebb6294f44131016557b53309a34d7f3dcfdcb53db4d'
out={}
for key in ['cat-fit','cat-11s','cat-occ736','dog-occ736']:
    species,variant=key.split('-')
    run=d/(d.name+'-'+key+'-r3')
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
        (d/(key+'.png')).write_bytes((cap/'main-Deconstruction.png').read_bytes())
    else:assert result.startswith('FAIL:')
    (d/(key+'.txt')).write_text(result+'\n'+trace,encoding='utf8')
    out[key]=dict(result=result,replies=len(rows),firstFrames=wire[1:4],minConfidence=min(x['confidence'] for x in hits),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']),weight=svc['inputs'][variant+'.pt'],raw=str(cap),hashes={p.name:sha(p) for p in [raw,cap/'trace.txt',cap/'result.txt',run/'source-input.json',run/'service-resources.json',run/'service.log']})
    print(key,len(rows),out[key]['minConfidence'],result[:65])
cat=out['cat-occ736']['firstFrames']
assert cat==out['cat-11s']['firstFrames'] and cat[:2]==out['cat-fit']['firstFrames']
for n in ['640','640-low','736','800']:
    lab=d/(d.name+'-occlusion-'+n)
    rows=read(lab/'rows.json')
    assert not read(lab/'resources.json')['guards']
    inputs=read(lab/'inputs.json')
    assert [inputs[str(i)] for i in (180,181,182)]==cat
    assert all(r['reply']['weights_sha256']==out['cat-occ736']['weight'] for r in rows)
    out[n]=dict(rows=sha(lab/'rows.json'),topCat=[max((x['confidence'] for x in r['reply']['detections'] if x['class']=='Cat'),default=None) for r in rows])
assert out['640']['topCat'][2] is None and out['640-low']['topCat'][2]<.399
assert min(out['736']['topCat'])>=.5
(d/'checks.json').write_text(json.dumps(out,indent=2)+'\n')

