"""Join the local run receipts with paired pre- and post-augmentation counts."""
import json
from pathlib import Path
from train_six_dev import digest
from score_six_boxes import score

def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))

def collect(key,script):
    logs=Path('Reports')/key
    artifact=Path('.codex-tmp/yolo-training/artifacts')/key
    g=read(logs/'resources.json')
    r=read(artifact/'report.json')
    assert g['exitCode']==0 and not g['guardStop'] and not r['accepted_for_deployment']
    assert r['run_id']==g['runId']==key
    assert digest(Path('Tools')/(script+'.py'))==g['runnerSha256']==r['runner']
    assert digest(Path('Tools')/(script+'_bounded.ps1'))==g['launcherSha256']
    if script=='train_statue_mosaic':
        assert r['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
        assert digest(artifact/'best.pt')==r['best']
        assert r['stats']['parameter_changed'] and r['stats']['optimizer_steps']>0
    else:
        assert r['status']=='SCALE_DEVELOPMENT_ONLY'
    r['receipt']=dict(start=read(logs/'preflight.json')['checkedAtUtc'],seconds=g['seconds'],
        min_free_ram_gib=min(s['freeRAMGiB'] for s in g['samples']),
        max_tree_mib=max(s['ownedTreeRSSMiB'] for s in g['samples']),
        hashes={f.name:digest(f) for f in [artifact/'report.json',logs/'stdout.txt',logs/'stderr.txt',logs/'resources.json']})
    return r

def main():
    smoke=collect('statue-win-mosaic-smoke-20261218','train_statue_mosaic')
    fit=collect('statue-win-mosaic-20261218','train_statue_mosaic')
    replay=collect('six-win-scale-mosaic-20261218-1','probe_statue_scale')
    assert replay['weight']==fit['best'] and replay['mosaic_fit']==fit['receipt']['hashes']['report.json']
    assert fit['observed']['images']==1580 and fit['observed']['multi']>0
    assert smoke['observed']['images']==79 and smoke['observed']['multi']>0
    old={}
    for folder,pin in [('six-win-scale-20261218-1','09b92a55d183fae1827e02c5ad428a32fb92991b3884eb3af92361724fe00e1c'),
                       ('six-win-scale-overlap-20261218-1','b45ecf7c4c296687c97fe77dd3e0bd06d090a74249b47bf00d8bf3917df6f2de')]:
        path=Path('Reports')/folder/'evidence.json'
        assert digest(path)==pin
        earlier=read(path)
        assert earlier['inputs']==replay['inputs']
        old.update(earlier['probes']['640-0.399'])
    new=replay['probes']['640-0.399']
    assert set(old)==set(new) and len(new)==26
    stats={}
    for key,row in new.items():
        split=row['split']
        assert split==old[key]['split']
        gt=[]
        for line in (replay['sources'][key]['yolo'] if split=='diagnostic' else
            (Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets')/('six-dev-'+fit['dev'][:12])/'statue'/split/'labels'/(key+'.txt')).read_text().splitlines()):
            gt.append(fit['names'][int(line.split()[0])])
        for label,counts in row['counts'].items():
            assert counts['tp']+counts['fn']==gt.count(label)
        if split=='diagnostic':
            labels=Path('TrainingData/statue-overlap-20261218.json')
            assert digest(labels)==replay['annotations']
            boxes=[(n,box) for n,*box in read(labels)['instances'][key]]
            assert score(fit['names'],boxes,row['predictions'])==row['counts']
    for split in ('train','valid','diagnostic'):
        stats[split]={name:{metric:sum(c[metric] for v in data.values() if v['split']==split for c in v['counts'].values())
                            for metric in ('tp','fp','fn')} for name,data in [('original',old),('mosaic',new)]}
    print(json.dumps(dict(smoke=smoke,fit=fit,replay=replay,counts=stats),indent=2))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main()
