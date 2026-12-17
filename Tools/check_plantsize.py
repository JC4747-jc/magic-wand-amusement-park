"""Re-score both native router results and optional overlap filtering."""
from check_occlusion_fit import load,sha,json,Path,score,Counter
from score_six_boxes import iou
import math,statistics,sys
sys.path.insert(0,str(Path('object-detection-demo').resolve()))
from scene_protocol import suppress_overlaps

def read(p,pin):
    raw=Path(p).read_bytes()
    assert sha(raw)==pin
    return json.loads(raw)

def match(gt,pred):
    left=set(range(len(gt)))
    for label,_,rect in sorted(pred,key=lambda x:-x[1]):
        overlap,index=max(((iou(rect,gt[j][1]),j) for j in left if gt[j][0]==label),default=(0,None))
        if overlap>=.5:left.remove(index)
    return left

def main():
    if not __debug__:raise RuntimeError('Enable assertions')
    d=load('six-win-compare-plantsize-20261218-1','probe_plantsize')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and d['measured_order']==[640,960,960,640,960,640,640,960]
    assert d['source']=='15e7dd494113d7f4f1e8837d83756176b155a6dd680010ee4a8450a124a2fefe'
    ref=read('Reports/interior-fit-20261218/comparison.json',d['source'])
    assert all(d[k]==ref[k] for k in ('settings','inputs','training','valid','positive','queue','torch','ultralytics'))
    queue=read('Reports/six-review-20261218/queue.json',d['valid'])
    fixed={r['key']:r for r in queue['queue'] if r['profile']=='plant' and r['split']=='valid'}
    assert len(fixed)==11
    names=['PottedPlant']
    assert set(d['profiles']['plant'])=={'confusers','interior','baseline'}
    for mode,v in d['profiles']['plant'].items():
        prior=ref['profiles']['plant'][mode]
        assert v['sha256']==prior['sha256'] and set(v['frames'])==set(prior['frames']) and len(v['frames'])==24
        for size in ['640','960']:
            times=[]
            summary=v.setdefault('summary',{})[size]={}
            for key,pair in v['frames'].items():
                assert set(pair)=={'640','960'}
                r=pair[size]
                assert r['shape'][:2]==[1,3] and max(r['shape'][2:])==int(size)
                assert len(r['ms'])==4 and all(math.isfinite(t) and t>0 for t in r['ms'])
                times.extend(r['ms'])
                orig=prior['frames'][key]
                gt=orig['gt']
                pred=r['detections']
                if size=='640':assert pred==orig['detections']
                assert len(pred)<=8 and all(c in names and .399<=p<=1 for c,p,_ in pred)
                boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(c,p,*box)),index=i)
                       for i,(c,p,box) in enumerate(pred)]
                kept=[pred[b['index']] for b in suppress_overlaps(boxes,names)]
                group=orig['group']
                assert (key in fixed)==(group=='valid')
                for label,items in [('router',pred),('filtered',kept)]:
                    counts=score(names,gt,items)[names[0]]
                    missed=match(gt,items)
                    assert counts['fn']==len(missed)
                    if size=='640':assert counts==orig['counts' if label=='router' else 'filtered'][names[0]]
                    stat=summary.setdefault(label,{}).setdefault(group,Counter())
                    stat.update(counts)
                    r[label]=dict(counts,missed=sorted(missed))
                    if key in fixed:
                        assert orig['image']==fixed[key]['image'] and gt==fixed[key]['gt']
                        small=[j for j,(_,(l,t,x,y)) in enumerate(gt) if min(x-l,y-t)*640/max(fixed[key]['size'])<48]
                        stat['small']+=len(small)
                        stat['smallHit']+=len(set(small)-missed)
            assert len(times)==96 and summary['router']['valid']['small']==6
            summary.update(median=statistics.median(times),p95=sorted(times)[math.ceil(.95*len(times))-1])
            print(mode,size,summary['router'],round(summary['median'],2),round(summary['p95'],2),summary['router']==summary['filtered'])
        print([k for k,pair in v['frames'].items() if pair['640']['router']!=pair['960']['router']])
    d.pop('training')
    d['independent_review']=False
    out=Path('Reports/plant-size-20261218')
    out.mkdir(exist_ok=True)
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())

if __name__=='__main__':main()
