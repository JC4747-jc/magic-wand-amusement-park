"""Verify the two-model comparison and separate development validation from additions."""
from pathlib import Path
from collections import Counter
from score_six_boxes import score
from six_review import sha,base,json

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    key='six-win-compare-occlusion-20261218-2'
    raw=(base/'artifacts'/key/'report.json').read_bytes()
    d=json.loads(raw)
    resources=(Path('Reports')/key/'resources.json').read_bytes()
    g=json.loads(resources)
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and not d['accepted_for_deployment']
    assert g['runId']==d['run_id']==key and not g['guardStop'] and g['exitCode']==0
    assert g['runnerSha256']==d['runner']==sha(Path('Tools/probe_occlusion.py').read_bytes())
    assert g['launcherSha256']==sha(Path('Tools/probe_occlusion_bounded.ps1').read_bytes())
    truth={}
    for name,path,field in [('delta','review-occlusion-20261218/delta.json','added'),('queue','six-review-20261218/queue.json','queue')]:
        b=Path('Reports',path).read_bytes()
        assert sha(b)==d[name]
        for r in json.loads(b)[field]:
            if r['profile'] in ('pet','room') and (name=='delta' or r['split']=='valid'):
                truth[r['key']]=r
    assert len(truth)==52
    d.update(report_sha256=sha(raw),resources_sha256=sha(resources),sampled_min_free_ram_gib=min(s['freeRAMGiB'] for s in g['samples']))
    for n in ('pet','room'):
        for mode in ('baseline','candidate'):
            v=d['profiles'][n][mode]
            assert set(v['frames'])=={k for k,r in truth.items() if r['profile']==n}
            for split in ('valid','candidate'):
                totals={c:Counter() for c in v['classes']}
                count=0
                for k,f in v['frames'].items():
                    r=truth[k]
                    assert f['split']==r['split'] and f['image']==r['image']
                    if split!=r['split']:continue
                    assert score(totals,r['gt'],f['detections'])==f['counts']
                    for c,t in f['counts'].items():totals[c].update(t)
                    count+=1
                assert count=={'pet':{'valid':16,'candidate':6},'room':{'valid':25,'candidate':5}}[n][split]
                v[split]=dict(images=count,classes=totals)
                print(n,mode,split,dict(sum(totals.values(),Counter())),dict(totals.get('chair',{})))
            for c,t in v['classes'].items():
                assert all(v['valid']['classes'][c][k]+v['candidate']['classes'][c][k]==a for k,a in t.items())
    out=Path('Reports/occlusion-check-20261218')
    out.mkdir(exist_ok=True)
    (out/'evidence.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    print(d['sampled_min_free_ram_gib'])
if __name__=='__main__':main()
