"""Verify paired fixed validation, isolated positives and negative controls."""
from check_occlusion_fit import load,sha,json,Path,score,Counter
import sys
sys.path.insert(0,str(Path('object-detection-demo').resolve()))
from scene_protocol import suppress_overlaps

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    d=load('six-win-compare-confusers-20261218-1','probe_confusers')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY'
    out=Path('Reports/confusers-20261218')
    def read(path,pin):
        data=Path(path).read_bytes()
        assert sha(data)==pin
        return json.loads(data)
    fixed=read('Reports/six-624-20261218/validation.json','9e0349eb27ec7f3c16329d2313033c77adcf59a6f59dc4f85f331b0766773553')
    neg=read('Reports/negatives-20261218/comparison.json','16ba4f81ea381c79a9f84048d850cc2a36d7e673407697a9a620df020f4ab6b5')
    pos=read('TrainingData/trio-20261218.json',d['positive'])
    meta=read(out/'audit.json','7f27f1d896e7e329c6569a69e468ccacc8544d876253f01638b9ccc56abf40fd')
    added=read('TrainingData/confusers-20261218.json',meta['manifest'])
    assert not meta['conflicts'] and sha((out/'labels.zip').read_bytes())==meta['labels']
    assert all(d[k]==fixed[k]==neg[k] for k in ('settings','inputs','torch','ultralytics'))
    assert set(d['profiles'])=={'tree','plant'}
    for n,models in d['profiles'].items():
        assert set(models)=={'distance','confusers'}
        a,b=[d['training'][n+'-'+k] for k in ('distance','confusers')]
        assert a==fixed['training'][n]
        assert all(a[k]==b[k] for k in ('options','source','names','dev','policy','torch','ultralytics'))
        assert b['additional_labels']==meta['labels']
        assert a['splits']['valid']==b['splits']['valid']
        at,bt=[m['splits']['train'] for m in (a,b)]
        assert at['boxes']==bt['boxes'] and at['images']+10==bt['images']
        assert b['stats']['batches']==((bt['images']+3)//4)*20
        names=b['names']
        groups={'valid':fixed['profiles'][n]['expanded']['frames'],
                'negative':neg['profiles'][n]['expanded']['frames'],
                'positive':{r['id']:dict(image=r['sha256'],gt=[[c,box] for c,*box in r['boxes']])
                            for r in pos['records'] if r['profile']==n}}
        for mode,v in models.items():
            assert v['sha256']==d['training'][n+'-'+mode]['best']
            assert set(v['frames'])==set().union(*groups.values())
            sums=v['summary']={}
            for g,truth in groups.items():
                stat=sums[g]=dict(counts=Counter(),filtered=Counter())
                for k,r in truth.items():
                    f=v['frames'][k]
                    assert f['group']==g and r['gt']==f['gt'] and r['image']==f['image']
                    assert f['image'] not in {x['sha256'] for x in added['records']}
                    pred=f['detections']
                    if mode=='distance' and g!='positive':assert pred==r['detections']
                    boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(c,conf,*box)),index=i)
                           for i,(c,conf,box) in enumerate(pred)]
                    assert f['kept']==[x['index'] for x in suppress_overlaps(boxes,names)]
                    for field,items in [('counts',pred),('filtered',[pred[j] for j in f['kept']])]:
                        assert score(names,r['gt'],items)==f[field]
                        stat[field].update(f[field][names[0]])
                print(n,mode,g,dict(stat['filtered']))
            if n=='tree':
                review=fixed['sensitivity']
                f=v['frames'][review['key']]
                val=sums['valid']['counts'].copy()
                val.subtract(f['counts']['Tree'])
                val.update(score(names,f['gt']+[review['additional_visible_box']],f['detections'])['Tree'])
                v['willow_sensitivity_only']=val
                print('alternate',dict(val))
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    print(d['min_sample_ram'])
if __name__=='__main__':main()
