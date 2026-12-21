"""Verify the two bounded local runs and compare fixed development settings."""
from pathlib import Path
import sys, hashlib, json

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'Tools'))
from tree_coverage_dataset import prepare_coverage,scripts

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(p):
    return json.loads(p.read_bytes().decode('utf-8-sig'))

for name,source in scripts().items():
    assert source==(root/'Tools'/name).read_bytes()
_,names,data=prepare_coverage('tree')
baseline=read(here.parent/'tree-716-results-20261219/fit.json')
for mode, epochs in [('smoke',1),('fit',20)]:
    run='tree-win-coverage-'+mode+'-20261221'
    folder=root/'.codex-tmp/yolo-training/artifacts'/run
    target=here/(mode+'.json')
    resource=here/(mode+'-resources.json')
    assert sha(target)==sha(folder/'report.json')
    assert sha(resource)==sha(here.parent/run/'resources.json')
    r=read(target)
    g=read(resource)
    assert r['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not r['accepted_for_deployment']
    assert g['runId']==r['run_id']==run and g['exitCode']==0 and not g['guardStop']
    assert g['runnerSha256']==r['runner']==sha(root/'Tools/train_tree_coverage.py')
    assert g['launcherSha256']==sha(root/'Tools/train_tree_coverage_bounded.ps1')
    assert r['dataset_helper']==sha(root/'Tools/tree_coverage_dataset.py')
    assert r['policy']==sha(root/'Tools/windows_statue_training_policy.py')
    assert r['dev']==data['dev_sha256'] and r['source']==baseline['source']
    assert r['splits']==data['profiles']['tree'] and r['names']==names
    assert r['loaded']=={k:dict(images=v['images'],classes=v['classes']) for k,v in r['splits'].items()}
    assert r['stats']['batches']==17*epochs and len(r['metrics'])==epochs
    assert r['stats']['parameter_changed'] and r['stats']['optimizer_steps']>0
    assert r['best']==sha(folder/'best.pt')
    if mode=='fit':
        assert r['options']==baseline['options'] and r['splits']['valid']==baseline['splits']['valid']
        for model in [baseline,r]:
            print(model['run_id'],max(float(m['metrics/mAP50-95(B)']) for m in model['metrics']))
    print(mode,sha(target),g['seconds'],min(s['freeRAMGiB'] for s in g['samples']),min(s['gpu_free_bytes'] for s in r['samples'])//1048576)

from prepare import build,prior,scripts as replay_scripts

def iou(a,b):
    def area(r):return (r[2]-r[0])*(r[3]-r[1])
    overlap=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return overlap/(area(a)+area(b)-overlap)

def score(predictions,targets):
    boxes=sorted((p for p in predictions if p['confidence']>=.5),key=lambda p:-p['confidence'])
    remaining=list(targets)
    for p in boxes:
        if remaining:
            hit=max(remaining,key=lambda b:iou(p['xyxy'],b))
            if iou(p['xyxy'],hit)>=.5:remaining.remove(hit)
    return dict(boxes=len(boxes),trigger=int(bool(boxes)),hits=len(targets)-len(remaining),miss=len(remaining))


plan=build()
assert plan==read(here/'plan.json')
run='tree-baseline-positive-20261221'
rep=read(here/'report.json')
res=read(here/'resources.json')
assert sha(here/'report.json')==sha(root/'.codex-tmp/yolo-training/artifacts'/run/'report.json')
assert sha(here/'resources.json')==sha(here.parent/run/'resources.json')
assert res['runId']==run and res['exitCode']==0 and not res['guardStop'] and not res['trainingAttempted']
for name,text in replay_scripts().items():
    assert hashlib.sha256(text.encode()).hexdigest()==res['runnerSha256' if name.endswith('.py') else 'launcherSha256']
assert rep['plan_sha256']==sha(here/'plan.json') and rep['protected_inputs_unchanged'] and rep['status']=='DIAGNOSTIC_COMPLETED'
assert rep['admission']['runner_sha256']==res['runnerSha256'] and not rep['production_activated']
model,=rep['models']
assert model['sha256']==read(here/'fit.json')['best']
rows=plan['diagnostic_images']
assert rep['input_hashes']=={v['source_path']:v['sha256'] for v in rows}
assert sha(prior/'checks.json')=='8f0d919271518751dc6af87609173e92c3d3c804aa5baebfc01d20cf755ba78e'
assert sha(prior/'checks960.json')=='af4fd4962a02088350d9c4f7192325a24a1f7f25209ef3e8d34a3cfb40cd1e86'
comparison=read(prior/'checks.json')['cases']+read(prior/'checks960.json')
for i,(r,p,c) in enumerate(zip(rows+rows[88:106],model['images'],comparison,strict=True)):
    assert r['image_id']==p['image_id']==c['id'] and p['imgsz']==(640 if i<114 else 960)
    c['size']=p['imgsz']
    c['negative']=c.pop('new')
    c['positive']=score(p['predictions'],[v['xyxy_pixels'] for v in r.get('boxes',[])])
    if i<88:
        del c['positive']['hits'],c['positive']['miss']
summary={}
for key,part in [('context',comparison[:88]),('miti640',comparison[88:106]),('tree',comparison[106:114]),('miti960',comparison[114:])]:
    summary[key]={name:{k:sum(c[name][k] for c in part) for k in part[0][name]} for name in ['old','negative','positive']}
    print(key,summary[key]['positive'])
checks=dict(results=summary,cases=comparison,approved=False)
if not (here/'checks.json').exists():(here/'checks.json').write_bytes(json.dumps(checks,indent=2).encode())
assert read(here/'checks.json')==checks
