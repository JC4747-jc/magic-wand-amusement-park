"""Verify the two bounded local runs and compare fixed development settings."""
from pathlib import Path
import sys, hashlib, json

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'Tools'))
from tree_contrast_dataset import prepare_contrast

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(p):
    return json.loads(p.read_bytes().decode('utf-8-sig'))

_,names,data=prepare_contrast('tree')
baseline=read(here.parent/'tree-716-results-20261219/fit.json')
for mode, epochs in [('smoke',1),('fit',20)]:
    run='tree-win-contrast-'+mode+'-20261221'
    folder=root/'.codex-tmp/yolo-training/artifacts'/run
    target=here/(mode+'.json')
    resource=here/(mode+'-resources.json')
    assert sha(target)==sha(folder/'report.json')
    assert sha(resource)==sha(here.parent/run/'resources.json')
    r=read(target)
    g=read(resource)
    assert r['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not r['accepted_for_deployment']
    assert g['runId']==r['run_id']==run and g['exitCode']==0 and not g['guardStop']
    assert g['runnerSha256']==r['runner']==sha(root/'Tools/train_tree_contrast.py')
    assert g['launcherSha256']==sha(root/'Tools/train_tree_contrast_bounded.ps1')
    assert r['dataset_helper']==sha(root/'Tools/tree_contrast_dataset.py')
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
