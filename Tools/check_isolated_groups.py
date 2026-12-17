"""Recompute image-level counts and keep negative-frame errors distinct."""
from check_occlusion_fit import load,sha,json,Path,score,Counter
from zipfile import ZipFile

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    d=load('six-win-compare-isolated-20261218-1','probe_isolated_groups')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY'
    out=Path('Reports/isolated-groups-20261218')
    raw=(out/'audit.json').read_bytes()
    assert sha(raw)==d['audit'] and not json.loads(raw)['conflicts']
    assert sha((out/'labels.zip').read_bytes())==json.loads(raw)['labels']
    with ZipFile(out/'labels.zip') as z:
        manifest=z.read('isolated-groups-20261218.json')
        assert sha(manifest)==d['manifest'] and z.testzip() is None
        rows=json.loads(manifest)['records']
        for n,profile in d['profiles'].items():
            truth={r['id']:r for r in rows if r['profile']==n}
            names=json.loads(z.read(n+'/data.yaml').decode().split('names: ')[1])
            assert len(truth)==8 and sum(not r['boxes'] for r in truth.values())==3
            for model,v in profile.items():
                assert set(v['frames'])==set(truth)
                for field in ('counts','filtered'):
                    classes={c:Counter() for c in names}
                    negatives=Counter()
                    for k,f in v['frames'].items():
                        r=truth[k]
                        assert f['image']==r['sha256'] and [[c,*b] for c,b in f['gt']]==r['boxes']
                        lines=z.read(n+'/diagnostic/labels/'+k+'.txt').splitlines()
                        assert len(lines)==len(f['gt'])
                        pred=f['detections'] if field=='counts' else [f['detections'][j] for j in f['kept']]
                        assert score(names,f['gt'],pred)==f[field]
                        for c,t in f[field].items():
                            classes[c].update(t)
                            if not f['gt']:negatives[c]+=t['fp']
                    if field=='counts':assert classes==v['classes']
                    v[field+'_summary']=dict(classes=classes,background_fp=negatives)
                    print(n,model,field,{c:dict(t) for c,t in classes.items() if sum(t.values())},dict(negatives))
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    print(d['min_sample_ram'])
if __name__=='__main__':main()
