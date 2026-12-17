"""Re-score held animal groups at native resolution from the committed pixel boxes."""
from statue_herd import manifest,pin,out,sha
from statue_diversity import select
from score_six_boxes import score
from pathlib import Path
from collections import Counter
import json,sys

def digest(p):return sha(Path(p).read_bytes())
def read(p):return json.loads(Path(p).read_bytes().decode('utf-8-sig'))

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    sys.path.insert(0,str(Path('object-detection-demo').resolve()))
    from scene_protocol import suppress_overlaps
    prev=Path('Reports/statue-diverse-20261218/comparison.json')
    assert digest(prev)=='1c2bf7cde177cbf7bb22c7c42fabe205d496e3e8a5229e98d28c3529105346b2'
    old=read(prev)
    assert digest(manifest)==pin
    rows={str(r['id']):r for r in read(manifest)['records']}
    assert len(rows)==7 and not set(rows)&set(old['sources'])
    assert not {r['sha256'] for r in rows.values()}&{v[1] for v in old['sources'].values()}
    result=dict(previous=digest(prev),manifest=pin,runs={},deployment=False,independent_review=False)
    names=['Statue','BronzeBeast']
    for model in ('base','rider'):
        key='six-win-scale-herd-'+model+'-20261218'
        path=Path('.codex-tmp/yolo-training/artifacts')/key/'report.json'
        res=Path('Reports')/key/'resources.json'
        g=read(res);d=read(path)
        assert g['exitCode']==0 and not g['guardStop'] and d['run_id']==g['runId']==key
        assert d['status']=='SCALE_DEVELOPMENT_ONLY' and not d['accepted_for_deployment']
        assert d['inputs']==old['service'] and old['runs'][model]['weight']==d['weight']
        assert g['runnerSha256']==d['runner']==digest('Tools/probe_statue_herd.py')
        assert g['launcherSha256']==digest('Tools/probe_statue_herd_bounded.ps1')
        assert d['selector']==digest('Tools/statue_diversity.py')=='906002f986a2f5f4e2120d3fed9bf71bc2040e86c2a29f663bf597bcbcd3a4ee'
        assert d['scorer']==digest('Tools/score_six_boxes.py')
        assert d['adapter']==digest('Tools/statue_herd.py') and d['audit']==digest(out/'audit.json')
        run=result['runs'][model]=dict(weight=d['weight'],runner=d['runner'],report=digest(path),
            resources=digest(res),sampled_min_ram_gib=min(s['freeRAMGiB'] for s in g['samples']),trials={})
        assert set(d['probes'])=={'640-0.399','640-0.15','640-0.01','960-0.399'}
        for tag,frames in d['probes'].items():
            assert set(frames)==set(rows)
            trial=run['trials'][tag]=dict(frames={},raw=Counter(),current=Counter(),alternative=Counter(),changed=0)
            for k,f in frames.items():
                assert f['image']==rows[k]['sha256']
                gt=[(n,box) for n,*box in rows[k]['boxes']]
                raw=f['before_filter']
                candidates=[dict(zip(('class','confidence','x1','y1','x2','y2'),(n,c,*b)),index=i)
                            for i,(n,c,b) in enumerate(raw)]
                current=[raw[v['index']] for v in suppress_overlaps(candidates,names)]
                assert current==f['predictions']
                alt=select(raw,current)
                assert alt==f['alternative']
                trial['changed']+=int(current!=alt)
                details=trial['frames'][k]=dict(raw=raw,current=current,alternative=alt,targets=len(gt))
                for stage,boxes in [('raw',raw),('current',current),('alternative',alt)]:
                    counts=score(names,gt,boxes)
                    if stage!='raw':assert counts==f['counts' if stage=='current' else 'alternative_counts']
                    totals=Counter()
                    for n in names:totals.update(counts[n])
                    details[stage+'_counts']=totals
                    trial[stage].update(totals)
            print(model,tag,trial['raw'],trial['current'],trial['changed'])
    (out/'comparison.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())

if __name__=='__main__':main()
