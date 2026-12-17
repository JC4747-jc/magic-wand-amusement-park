"""Check held negative frames; export a separate, unapproved willow correction."""
from check_occlusion_fit import load,sha,json,Path,score
from zipfile import ZipFile
from verify_six_624 import inspect_archive
import sys
sys.path.insert(0,str(Path('object-detection-demo').resolve()))
from scene_protocol import suppress_overlaps

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    out=Path('Reports/negatives-20261218')
    d=load('six-win-compare-negatives-20261218-1','probe_negatives')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY'
    audit=(out/'audit.json').read_bytes()
    assert sha(audit)=='6165ada40e844be603c58d8d643a672d45d34b320b0abc97b6d63720f1726604'
    meta=json.loads(audit)
    assert sha((out/'labels.zip').read_bytes())==meta['labels'] and not meta['conflicts']
    prior=Path('Reports/six-624-20261218/validation.json').read_bytes()
    assert sha(prior)=='9e0349eb27ec7f3c16329d2313033c77adcf59a6f59dc4f85f331b0766773553'
    fixed=json.loads(prior)
    assert all(fixed[k]==d[k] for k in ('settings','inputs','training'))
    assert set(d['profiles'])=={'plant','tree'}
    with ZipFile(out/'labels.zip') as z:
        manifest=z.read('negatives-20261218.json')
        assert sha(manifest)==meta['manifest']==d['queue'] and z.testzip() is None
        rows=json.loads(manifest)['records']
        assert set(meta['backgrounds'])=={r['id'] for r in rows}
        for n,models in d['profiles'].items():
            truth={r['id']:r for r in rows if r['profile']==n}
            assert len(truth)=={'plant':10,'tree':5}[n]
            assert models.keys()==fixed['profiles'][n].keys()
            names=json.loads(z.read(n+'/data.yaml').decode().split('names: ')[1])
            for mode,v in models.items():
                assert v['sha256']==fixed['profiles'][n][mode]['sha256']
                assert v['frames'].keys()==truth.keys() and v['status']=='OK'
                raw=kept=hits=0
                for k,f in v['frames'].items():
                    assert not z.read(n+'/diagnostic/labels/'+k+'.txt')
                    assert truth[k]['sha256']==f['image'] and truth[k]['boxes']==f['gt']==[]
                    pred=f['detections']
                    boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(c,conf,*b)),index=i)
                           for i,(c,conf,b) in enumerate(pred)]
                    assert f['kept']==[b['index'] for b in suppress_overlaps(boxes,names)]
                    assert score(names,[],pred)==f['counts']
                    assert score(names,[],[pred[i] for i in f['kept']])==f['filtered']
                    hits+=bool(pred)
                    raw+=len(pred)
                    kept+=len(f['kept'])
                assert v['classes'][names[0]]==dict(tp=0,fn=0,fp=raw)
                v['false_positives']=dict(images=hits,boxes=raw,after_filter=kept)
                print(n,mode,v['false_positives'])
    archive=Path('.codex-tmp/yolo-training/six-dev-624-20261218.zip')
    doc,_=inspect_archive(archive)
    assert not {r['sha256'] for r in rows}&{r['sha256'] for r in doc['images'].values()}
    review=fixed['sensitivity']
    key=review['key'].split('/')[1]
    item=doc['images']['tree/valid/images/'+key+'.jpg']
    with ZipFile(archive) as z:
        original=z.read(item['label'])
    assert sha(original)==item['label_sha256'] and len(original.splitlines())==1
    w,h=960,1080
    c,(l,t,r,b)=review['additional_visible_box']
    assert c=='Tree' and 0<=l<r<=w and 0<=t<b<=h
    line=f'0 {(l+r)/(2*w):.9f} {(t+b)/(2*h):.9f} {(r-l)/w:.9f} {(b-t)/h:.9f}'
    corrected=original.rstrip()+b'\n'+line.encode()+b'\n'
    for label,expected in zip(corrected.splitlines(),[[12,44,844,1032],[l,t,r,b]],strict=True):
        cls,x,y,a,e=map(float,label.split())
        assert cls==0 and [round((x-a/2)*w),round((y-e/2)*h),round((x+a/2)*w),round((y+e/2)*h)]==expected
    (out/(key+'.proposed.txt')).write_bytes(corrected)
    d['correction']=dict(review,original=item,proposed_sha256=sha(corrected),applied=False)
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    print(d['min_sample_ram'],sha(corrected))
if __name__=='__main__':main()
