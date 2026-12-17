"""Compare the four local statue weights on identical non-training photos."""
import json,sys
from collections import Counter
from pathlib import Path
from score_six_boxes import score
from prepare_statue_pose import sha,out
from zipfile import ZipFile

def read(p):return json.loads(p.read_bytes().decode('utf-8-sig'))
def digest(p):return sha(p.read_bytes())

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    sys.path.insert(0,str(Path('object-detection-demo').resolve()))
    from scene_protocol import suppress_overlaps
    root=Path('.codex-tmp/yolo-training')
    artifacts=root/'artifacts'
    old=Path('Reports/statue-diverse-20261218/comparison.json')
    herd=Path('Reports/statue-herd-20261218/comparison.json')
    assert digest(old)=='1c2bf7cde177cbf7bb22c7c42fabe205d496e3e8a5229e98d28c3529105346b2'
    assert digest(herd)=='6b499d215d26d6a258c4fd4244fa64b27d6f702a3907c60c0ebd05699962a7f1'
    result=dict(runs={},trials={},deployment=False,independent_review=False,prior=[digest(old),digest(herd)])
    def verify(key,script):
        p=artifacts/key/'report.json'
        res=Path('Reports')/key/'resources.json'
        d=read(p);g=read(res)
        assert d['run_id']==g['runId']==key and g['exitCode']==0 and not g['guardStop']
        assert not d['accepted_for_deployment']
        assert g['runnerSha256']==d['runner']==digest(Path('Tools/'+script+'.py'))
        assert g['launcherSha256']==digest(Path('Tools/'+script+'_bounded.ps1'))
        result['runs'][key]=dict(report=digest(p),resources=digest(res),seconds=g['seconds'],
            sampled_min_ram_gib=min(x['freeRAMGiB'] for x in g['samples']))
        return d
    fit=verify('statue-win-pose-20261218','train_statue_pose')
    d=verify('six-win-scale-pose-20261218','probe_statue_pose')
    assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and d['status']=='SCALE_DEVELOPMENT_ONLY'
    assert fit['stats']['parameter_changed'] and fit['stats']['batches']==540 and len(fit['metrics'])==20
    assert fit['observed']['images']==2120 and fit['observed']['multi']>0
    assert d['pose_fit']==result['runs'][fit['run_id']]['report']
    assert fit['best']==d['weight']==digest(artifacts/fit['run_id']/'best.pt')
    assert d['audit']==digest(out/'audit.json')
    assert fit['dev']==read(out/'audit.json')['candidate']==digest(root/'statue-pose-dev-20261218.zip')
    assert d['inputs']==read(old)['service']
    result['fit']={k:fit[k] for k in ('source','dev','options','observed','splits','best','policy','torch','ultralytics')}
    result['inputs']=d['inputs']
    prior={}
    for model in ('base','rider'):
        sources=[]
        for doc,key in [(read(old),'six-win-scale-diverse-'+model+'-stress-20261218'),(read(herd),'six-win-scale-herd-'+model+'-20261218')]:
            p=artifacts/key/'report.json'
            assert digest(p)==doc['runs'][model]['report']
            assert read(p)['inputs']==d['inputs'] and read(p)['weight']==doc['runs'][model]['weight']
            sources.append(read(p)['probes'])
        prior[model]=sources
    previous=Path('Reports/statue-pack-20261218/comparison.json')
    assert digest(previous)=='0c1a3c046d830b8abbf4070c7baf11546cb2bc4113fe48a466a1bf1e521f79ee'
    result['prior'].append(digest(previous))
    prev=read(previous)
    run='six-win-scale-pack-20261218'
    path=artifacts/run/'report.json'
    assert digest(path)==prev['runs'][run]['report']
    assert read(path)['inputs']==d['inputs'] and read(path)['weight']==prev['fit']['best']
    assert all(fit[k]==prev['fit'][k] for k in ('options','source','policy','torch','ultralytics'))
    prior['pack']=[read(path)['probes']]*2
    with ZipFile(root/'statue-pose-dev-20261218.zip') as z:
        train={sha(z.read(k)) for k in z.namelist() if k.startswith('statue/train/images/')}
        assert len(train)==106
    assert set(d['probes'])=={'640-0.399','640-0.15','640-0.01','960-0.399'}
    for tag,frames in d['probes'].items():
        assert Counter(r['split'] for r in frames.values())==dict(train=106,valid=20,herd=7,groups=8,overlap=3)
        assert len({r['image'] for r in frames.values()})==144
        summary=result['trials'][tag]=dict(totals={},frames={})
        for k,r in frames.items():
            split=r['split']
            assert (r['image'] in train)==(split=='train')
            if split=='train':continue
            gt=r['truth']
            item=summary['frames'][k]=dict(split=split,image=r['image'],truth=gt)
            for model,t in [('pose',r)]+[(m,s[int(split=='herd')][tag][k]) for m,s in prior.items()]:
                assert t['truth']==gt and t['image']==r['image'] and t['split']==split
                raw=t['before_filter']
                boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(n,c,*b)),index=i)
                       for i,(n,c,b) in enumerate(raw)]
                current=[raw[v['index']] for v in suppress_overlaps(boxes,fit['names'])]
                counts=score(fit['names'],gt,current)
                assert current==t['predictions'] and counts==t['counts']
                item[model]=counts
                if model=='pose':item.update(raw=raw,selected=current)
                total=summary['totals'].setdefault(split,{}).setdefault(model,Counter())
                for c in counts.values():total.update(c)
    print(result['trials']['640-0.399']['totals'])
    (out/'comparison.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())

if __name__=='__main__':main()

