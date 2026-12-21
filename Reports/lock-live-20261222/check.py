import json,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
base=d.parent/'selection-frame-20261222'
project=Path('D:/MagicMRSourceCandidate/20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
rows=lambda p:[json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines()]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
changes=read(base/'evidence.json')['changes']
assert all(sha(base/(Path(k).name+'.txt'))==v for k,v in changes.items())
results={}
for mode in ('cat','dog'):
 for run in (1,2):
    name=f'{d.name}-{mode}-occ736-r{run}'
    tag='-dog' if mode=='dog' else ''
    out=project/'.codex-tmp'/('pet-live'+tag+'-metric-checks-'+name)
    u=d.parent/('bridge-live-pet'+tag+'-metric')/name
    lab=d/name
    r=read(u/'resources.json')
    inputs=read(lab/'source-input.json')
    hashes={x['path']:x['sha256'] for x in inputs['payloadFiles']}
    assert changes.items()<=hashes.items()
    assert r['passed'] and not r['guardStop'] and r['exitCode']==0
    svc=read(lab/'service-resources.json')
    assert not svc['guardStops'] and svc['nativeExit']==0
    assert svc['sourceBase']=='a5d5e116d14fc26749cc6d68797824c2d1a3e8ff'
    assert sha(lab/'service.log')==svc['serviceLogSha256']
    weight=svc['inputs']['occ736.pt']
    for item in read(lab/'staged-delta.json'):
        p=project/item['path']
        assert (sha(p) if p.exists() else None)==item['oldSha256']
    hand,=out.glob('hand-samples-*.jsonl')
    samples=rows(hand)
    acts=[x for x in samples if x['spell_accepted']]
    assert [x['recognized'] for x in acts]==[1,2,4,8,2]+([8] if run==2 else [])
    replies=rows(out/'live-picf-replies.jsonl')
    frames={x['frame_id']:x for x in replies}
    assert len(frames)==len(replies)
    assert all(x['weights_sha256']==weight and x['model_validation']=='DEV_ONLY' and x['scene']=='pet' and x['status']=='OK' for x in replies)
    files=[hand,out/'live-picf-replies.jsonl',out/'result.txt',out/'trace.txt',lab/'service-resources.json',lab/'source-input.json',u/'resources.json',u/'unity.log']
    packet={}
    if run==2:
        wire=project.parent/d.name/name/'packets'
        files.extend([wire/'wire.jsonl',out/'main-Deconstruction.png'])
        assert sha(wire.parent.parent/'wire.py')==sha(d.parent/'pet-wire-20261222/wire.py')
        for x in rows(wire/'wire.jsonl'):
            key=x['frame_id'],x['timestamp']
            assert key not in packet and x['scene']=='pet'
            assert sha(wire/f'{key[0]}-{key[1]}.jpg')==x['sha256']
            packet[key]=x['sha256']
        assert all((x['frame_id'],x['timestamp']) in packet for x in replies)
    assert 'restored on third observation' in (out/'trace.txt').read_text()
    found=[]
    for event in acts:
        assert event['sample_valid'] and event['target_tracked_before'] and event['target_after']==event['target_before']==acts[0]['target_after']
        assert event['selection_source']==acts[0]['selection_source'] and event['selection_source']['frame_id']==4
        for field in ['selection_source','latest_source']:
            ref=event[field]
            frame=ref['frame_id']
            reply=frames[frame]
            assert ref['capture_ns']==10000000000+frame and ref['sent_timestamp_ms']==reply['timestamp']
            assert ref['label']==mode.title()
            hit,=[x for x in reply['detections'] if x['instance_id']==event['target_after']]
            assert hit['class']==ref['label'] and hit['confidence']>=.5
        found.append(dict(action=event['recognized'],latest=frame,stamp=reply['timestamp'],jpeg=packet.get((frame,reply['timestamp']))))
    assert all(a['latest']<b['latest'] for a,b in zip(found,found[1:]))
    trace=(out/'trace.txt').read_text()
    assert 'Same actor, dream content and affection restored on third observation' in trace and 'increased affection from 1 to 2 once' in trace
    if run==2:
        for part in ['Metric','Checks']:
            n='PetLiveRecognition'+part+'.cs'
            assert hashes['Assets/Editor/'+n]==sha(d/(n+'.txt'))
        assert sha(d/'tap.py')==svc['inputs']['tap.py']
        assert sha(out/'main-Deconstruction.png')==sha(d/(mode+'.png'))
    results[name]=dict(time=r['checkedAtUtc'],source=svc['sourceBase'],weight=weight,sessionTarget=acts[0]['target_after'],selection=acts[0]['selection_source'],selectionJpeg=packet.get((4,frames[4]['timestamp'])),actions=found,handSamples=len(samples),replyCount=len(frames),wireCount=len(packet),files={p.name:sha(p) for p in files})
    print(name,len(frames),len(packet),[x['latest'] for x in found])
(d/'evidence.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')