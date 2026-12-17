"""Recheck selected boxes against the opt-in protocol and score real development frames."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from score_six_boxes import score
from statue_diversity import select

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(p):
    return json.loads(p.read_bytes().decode('utf-8-sig'))

def main():
    if not __debug__: raise RuntimeError('Assertions required')
    service=Path('object-detection-demo')
    sys.path.insert(0,str(service.resolve()))
    from scene_protocol import suppress_overlaps
    prior=Path('Reports/rider-fit-20261218/comparison.json')
    assert sha(prior)=='ceeacb290376a763c3b3cef0b12061acafab6088f8b4e7ba64b5b18f08543fa1'
    old=read(prior)
    for k,v in old['service'].items():assert sha(service/k)==v
    root=Path('.codex-tmp/yolo-training/artifacts')
    names=['Statue','BronzeBeast']
    result=dict(parent='fe8b471a833ff5c152621e78189bf88938758242',prior=sha(prior),deployment=False,
                service=old['service'],sources={},runs={},changes=[])
    for model in ('base','rider'):
        key='six-win-scale-diverse-'+model+'-stress-20261218'
        report=root/key/'report.json'
        guard=Path('Reports')/key/'resources.json'
        g=read(guard)
        d=read(report)
        assert d['status']=='SCALE_DEVELOPMENT_ONLY' and not d['accepted_for_deployment']
        assert g['runId']==d['run_id']==key and g['exitCode']==0 and not g['guardStop']
        assert d['inputs']==old['service'] and d['audit']==old['audit']
        assert d['runner']==g['runnerSha256']==sha(Path('Tools/probe_statue_diverse.py'))
        assert g['launcherSha256']==sha(Path('Tools/probe_statue_diverse_bounded.ps1'))
        assert d['selector']==sha(Path('Tools/statue_diversity.py'))
        assert d['scorer']==sha(Path('Tools/score_six_boxes.py'))
        assert d['weight']==(old['previous_weight'] if model=='base' else old['fit']['best'])
        run=result['runs'][model]=dict(run=key,report=sha(report),resources=sha(guard),weight=d['weight'],
            min_sampled_ram_gib=min(v['freeRAMGiB'] for v in g['samples']),seconds=g['seconds'],trials={})
        assert set(d['probes'])=={'640-0.399','640-0.15','640-0.01','960-0.399'}
        for tag,rows in d['probes'].items():
            assert Counter(v['split'] for v in rows.values())==dict(train=89,valid=20,groups=8,overlap=3)
            assert 'geo-5453542' not in rows
            stats=run['trials'][tag]={}
            for k,row in rows.items():
                split=row['split']
                src=[split,row['image'],row['truth']]
                assert result['sources'].setdefault(k,src)==src
                raw=row['before_filter']
                boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(n,c,*b)),index=i)
                       for i,(n,c,b) in enumerate(raw)]
                current=[raw[obj['index']] for obj in suppress_overlaps(boxes,names)]
                assert current==row['predictions']
                picked=select(raw,current)
                assert picked==row['alternative']
                assert [t for t in picked if t[0]!='BronzeBeast']==[t for t in current if t[0]!='BronzeBeast']
                assert len(current)==len(picked)
                counts=score(names,row['truth'],current)
                alternative=score(names,row['truth'],picked)
                assert counts==row['counts'] and alternative==row['alternative_counts']
                if tag=='640-0.399' and k in old['frames']:
                    assert counts==old['frames'][k]['counts']['previous' if model=='base' else 'current']
                summary=stats.setdefault(split,dict(frames=0,eligible=0,changed=0,current=Counter(),alternative=Counter()))
                summary['frames']+=1
                summary['eligible']+=int(sum(n=='BronzeBeast' for n,_,_ in raw)>=3)
                for n in names:
                    summary['current'].update(counts[n])
                    summary['alternative'].update(alternative[n])
                if picked!=current:
                    summary['changed']+=1
                    result['changes'].append(dict(model=model,tag=tag,key=k,split=split,raw=raw,
                        current=current,alternative=picked,current_score=counts,alternative_score=alternative))
    assert len(result['sources'])==len({v[1] for v in result['sources'].values()})==120
    out=Path('Reports/statue-diverse-20261218')
    out.mkdir(exist_ok=True,parents=True)
    (out/'comparison.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    for model,run in result['runs'].items():
        print(model,run['min_sampled_ram_gib'],run['trials']['640-0.399']['groups'])
    print(len(result['changes']))

if __name__=='__main__':main()
