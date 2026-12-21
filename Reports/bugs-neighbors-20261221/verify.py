"""Audit the bounded diagnostic and replay identical boxes through the existing policy."""
from pathlib import Path
import hashlib,json,sys,subprocess
from collections import Counter
d=Path(__file__).resolve().parent
root=d.parents[1]
sys.path[:0]=[str(root/'Tools'),str(root/'object-detection-demo')]
from score_six_boxes import score
from scene_protocol import suppress_overlaps
from neighbors import consistent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
job='positive-neighbors-20261221-r1'
run=d.parent/job/'resources.json'
log=root/'.codex-tmp/yolo-training/artifacts'/job/'report.json'
r=read(log)
a=read(run)
plan=read(d/'candidate.json')
assert a['exitCode']==0 and not a['guardStop'] and r['status']=='DIAGNOSTIC_COMPLETED'
src=(d/'neighbors.py').read_bytes()
old=src[:src.index(b'    if run.name')]+src[src.index(b'    temp=run/'):]
assert hashlib.sha256(old).hexdigest()==r['experiment'] and not r['training_started']
job2=job.replace('-r1','-dedup')
run2=d.parent/job2/'resources.json'
log2=log.parents[1]/job2/'report.json'
r2=read(log2)
a2=read(run2)
assert read(d/'bugs-overlay.json')=={'deduplicate_overlaps':True}
assert not a2['guardStop'] and a2['exitCode']==0 and r2['status']=='DIAGNOSTIC_COMPLETED'
assert sha(d/'neighbors.py')==r2['experiment'] and not r2['training_started']
assert r2['plan_sha256']==r['plan_sha256'] and r2['weights']==r['weights']
assert a2['runnerSha256']==a['runnerSha256'] and a2['launcherSha256']==a['launcherSha256']
assert sha(d/'paired.py')==a['runnerSha256'] and sha(d/'paired.ps1')==a['launcherSha256']
assert sha(d/'candidate.json')==r['plan_sha256']
service=root/'object-detection-demo'
for n,h in plan['inputs'].items():
    assert sha((root/'Tools' if n=='score_six_boxes.py' else service)/n)==h
remote=json.loads(subprocess.check_output(['git','show',plan['parent']+':object-detection-demo/scene_profiles.json']))
assert remote['bugs']==read(service/'scene_profiles.json')['bugs']
ref=log.parents[1]/'positive-paired-20261221-r1/report.json'
assert sha(ref)==plan['ref']
prior={k:f for n,v in read(ref)['models'][0]['sets'].items() if 'train' not in n for k,f in v['frames'].items()}
assert len(prior)==24
names=remote['bugs']['allowed']
totals={}
changes=[]
for item in plan['items']:
    p=Path(item['source'])
    assert sha(p)==item['image']
    f=r['frames'][p.stem]
    if item['split']=='dev':
        assert prior[p.stem]['truth']==f['truth'] and prior[p.stem]['image']==item['image']
    else:
        assert item['label']==sha(p.parent.parent/'labels'/p.with_suffix('.txt').name)
    normal=f['normal']
    boxes=[dict(zip(('x1','y1','x2','y2'),b),confidence=s,**{'class':n}) for n,s,b in normal]
    kept=suppress_overlaps(boxes,set(names))
    clean=[b for b,k in zip(normal,boxes) if k in kept]
    actual=r2['frames'][p.stem]
    assert actual['normal']==clean and actual['truth']==f['truth'],p.stem
    if clean!=normal:changes.append(p.stem)
    for mode,det in [('normal',normal),('consistent',consistent(normal,f['mirror'])),('dedup',clean)]:
        counts=score(names,f['truth'],[b for b in det if b[1]>=.5])
        if mode!='dedup':assert counts==f['counts'][mode]
        else:f['counts'][mode]=counts
        for c in counts.values():totals.setdefault(item['split']+'-'+mode,Counter()).update(c)
assert all(totals[k]==v for k,v in r['totals'].items())
assert len(r2['frames'])==30
for split in ['dev','train-multi']:
    assert totals[split+'-dedup']==r2['totals'][split+'-normal']
print(totals,changes)
e=dict(totals=totals,changed=changes,frames=r['frames'],weights=r['weights'],parent=plan['parent'],
       resourceHash=sha(run),jobHash=sha(log),plan=sha(d/'candidate.json'),seconds=r['seconds'],
       minHostGiB=min(x['host_free_bytes'] for x in r['resource_samples'])/2**30,
       minGpuGiB=min(x['gpu_free_bytes'] for x in r['resource_samples'])/2**30)
e['dedup']=dict(jobHash=sha(log2),resourceHash=sha(run2),seconds=r2['seconds'],
    minHostGiB=min(x['host_free_bytes'] for x in r2['resource_samples'])/2**30,
    minGpuGiB=min(x['gpu_free_bytes'] for x in r2['resource_samples'])/2**30)
print(e['dedup'])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minHostGiB'],e['minGpuGiB'])

