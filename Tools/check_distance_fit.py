"""Recompute scores for the 19 validation photos, excluding new training frames."""
from check_occlusion_fit import load,sha,json,Path,score,Counter
import sys
sys.path.insert(0,str(Path('object-detection-demo').resolve()))
from scene_protocol import suppress_overlaps

def main():
    if not __debug__:raise RuntimeError("Assertions required")
    d=load('six-win-compare-expanded-20261218-1','replay_distance')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY'
    out=Path('Reports/six-624-20261218')
    catalog=(out/'catalog.json').read_bytes()
    assert sha(catalog)=='f360b01b0c346928d43d8be9ff58e01665da4e546ce62d05fe294c72779d3353'
    queue=Path('Reports/six-review-20261218/queue.json').read_bytes()
    assert sha(queue)==d['queue']
    assert set(d['profiles'])=={'plant','tree'}
    for n,models in d['profiles'].items():
        rows={r['key']:r for r in json.loads(queue)['queue'] if r['split']=='valid' and r['profile']==n}
        assert len(rows)=={'plant':11,'tree':8}[n]
        assert set(models)==({'baseline','candidate','expanded'} if n=='plant' else {'candidate','expanded'})
        fit=d['training'][n]
        assert fit['dev']==json.loads(catalog)['archive'] and fit['best']==models['expanded']['sha256']
        assert fit['source']=='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
        print(n,fit['best'],fit['min_sample_ram'],fit['stats']['batches'])
        for model,v in models.items():
            assert v['status']=='OK' and set(v['frames'])==set(rows)
            names=fit['names']
            sums={k:Counter() for k in ('counts','filtered')}
            for k,f in v['frames'].items():
                r=rows[k]
                assert r['image']==f['image'] and r['gt']==f['gt']
                record=json.loads(catalog)['images'][n+'/valid/images/'+k.split('/')[1]+'.jpg']
                assert record['sha256']==r['image'] and record['label_sha256']==r['label']
                pred=f['detections']
                boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(c,conf,*b)),index=i)
                       for i,(c,conf,b) in enumerate(pred)]
                assert f['kept']==[b['index'] for b in suppress_overlaps(boxes,names)]
                for field,items in [('counts',pred),('filtered',[pred[j] for j in f['kept']])]:
                    assert score(names,r['gt'],items)==f[field]
                    sums[field].update(f[field][names[0]])
            assert sums['counts']==v['classes'][names[0]]
            v['summary']=sums
            print(n,model,sums)
    # Post-hoc visual review only. Never edit the pinned validation labels.
    key='tree/commons-34656434'
    alternate=['Tree',[802,676,957,843]]
    review=dict(key=key,additional_visible_box=alternate,independent_review=False,
                status='POST_HOC_SENSITIVITY_ONLY',totals={})
    for model,v in d['profiles']['tree'].items():
        f=v['frames'][key]
        adjusted=v['summary']['counts'].copy()
        adjusted.subtract(f['counts']['Tree'])
        adjusted.update(score(['Tree'],f['gt']+[alternate],f['detections'])['Tree'])
        review['totals'][model]=adjusted
    d['sensitivity']=review
    print(review)
    print('replay RAM',d['min_sample_ram'])
    (out/'validation.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())

if __name__=='__main__':main()
