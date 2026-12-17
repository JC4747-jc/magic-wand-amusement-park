"""Compare the three pinned models on fixed validation only. Training replay kept separate."""
from six_review import Path,base,sha,json
from score_six_boxes import score
from collections import Counter

def load(key,script):
    raw=(base/'artifacts'/key/'report.json').read_bytes()
    res=Path('Reports',key,'resources.json').read_bytes()
    g=json.loads(res)
    r=json.loads(raw)
    assert g['exitCode']==0 and not g['guardStop'] and g['runId']==key==r['run_id']
    assert r['runner']==g['runnerSha256']==sha(Path('Tools',script+'.py').read_bytes())
    assert g['launcherSha256']==sha(Path('Tools',script+'_bounded.ps1').read_bytes())
    assert not r['accepted_for_deployment']
    r.update(report_hash=sha(raw),resource_hash=sha(res),min_sample_ram=min(s['freeRAMGiB'] for s in g['samples']))
    return r

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    import sys
    sys.path.insert(0,str(Path('object-detection-demo').resolve()))
    from scene_protocol import suppress_overlaps
    d=load('six-win-compare-replay-20261218-1','replay_occlusion')
    assert sha(Path('object-detection-demo/scene_protocol.py').read_bytes())==d['inputs']['scene_protocol.py']
    raw=Path('Reports/occlusion-check-20261218/evidence.json').read_bytes()
    assert sha(raw)==d['prior']=='b4d2a30ad6852891a0440f2ac929073665b7c62fa7f55738325ad47b07adacce'
    pre=json.loads(raw)
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and d['inputs']==pre['inputs']
    truth={}
    for tag,path,field in [('queue','six-review-20261218/queue.json','queue'),('delta','review-occlusion-20261218/delta.json','added')]:
        b=Path('Reports',path).read_bytes()
        assert sha(b)==pre[tag]==d[tag]
        truth.update({r['key']:r for r in json.loads(b)[field]})
    d['training']={}
    for n in ['pet','room']:
        f=load(n+'-win-occlusion-20261218-1','train_occlusion')
        assert f['report_hash']==d['fits'][n] and f['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
        assert f['stats']['parameter_changed'] and len(f['metrics'])==20 and f['stats']['batches']=={'pet':520,'room':340}[n]
        old=json.loads((base/'artifacts'/(n+'-win-transfer-20261218')/'report.json').read_bytes())
        assert all(old[k]==f[k] for k in ['options','source','torch','ultralytics','names','policy'])
        assert old['splits']['valid']==f['splits']['valid']
        assert old['best']==pre['profiles'][n]['candidate']['sha256']
        assert f['best']==sha((base/'artifacts'/f['run_id']/'best.pt').read_bytes())==d['profiles'][n]['candidate']['sha256']
        train=f['splits']['train']
        train['prior_alias_count']=train.pop('alias_count')
        d['training'][n]=f
        result=d['profiles'][n]
        versions=dict(production=pre['profiles'][n]['baseline'],transfer=pre['profiles'][n]['candidate'],added=result['candidate'])
        keys=set(versions['production']['frames'])
        assert len(keys)=={'pet':22,'room':30}[n]
        for split in ('valid','candidate'):
            subset=[k for k in sorted(keys) if truth[k]['split']==split]
            stats=result['validation' if split=='valid' else 'training_replay']={}
            for name,v in versions.items():
                assert set(v['frames'])==keys
                counts={c:Counter() for c in f['names']}
                filtered={c:Counter() for c in f['names']}
                changes={}
                for k in subset:
                    frame=v['frames'][k]
                    assert frame['split']==split and frame['image']==truth[k]['image']
                    assert score(counts,truth[k]['gt'],frame['detections'])==frame['counts']
                    for c,t in frame['counts'].items():counts[c].update(t)
                    raw_boxes=frame['detections']
                    boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(label,conf,*b)),index=i)
                           for i,(label,conf,b) in enumerate(raw_boxes)]
                    kept=[v['index'] for v in suppress_overlaps(boxes,f['names'])]
                    after=score(filtered,truth[k]['gt'],[raw_boxes[i] for i in kept])
                    for c,t in after.items():filtered[c].update(t)
                    if len(kept)!=len(boxes):changes[k]=dict(kept=kept,after=after)
                total=sum(counts.values(),Counter())
                stats[name]=dict(total=total,classes=counts,images=len(subset))
                stats[name]['offline_dedup']=dict(classes=filtered,changes=changes)
                print(n,split,name,dict(total),dict(sum(filtered.values(),Counter())))
                if split=='valid' and name=='added':print(counts)
    out=Path('Reports/occlusion-fit-20261218')
    out.mkdir(exist_ok=True)
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    print([v['min_sample_ram'] for v in d['training'].values()])
if __name__=='__main__':main()
