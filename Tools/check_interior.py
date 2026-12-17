"""Recompute post-filter results, including small-object matches and image-level changes."""
from check_occlusion_fit import load,sha,json,Path,score,Counter
from score_six_boxes import iou
from PIL import Image,ImageDraw
from zipfile import ZipFile
import io,sys
sys.path.insert(0,str(Path('object-detection-demo').resolve()))
from scene_protocol import suppress_overlaps

def read(path,pin):
    raw=Path(path).read_bytes()
    assert sha(raw)==pin
    return json.loads(raw)

def main():
    if not __debug__:raise RuntimeError('Run with assertions')
    d=load('six-win-compare-interior-20261218-1','probe_interior')
    prev=read('Reports/confusers-20261218/comparison.json','d0f2fbae30293e281023348ebbca505aaeef43c3407da827e8df13e9354983f4')
    q=read('Reports/six-review-20261218/queue.json',d['valid'])
    fixed={r['key']:r for r in q['queue'] if r['profile']=='plant' and r['split']=='valid'}
    added=read('TrainingData/plant-interior-20261218.json','9e4c618e6b82287af34e63b74bcbaf929d83610d877271a71057dc0a54c0b4bc')
    assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and set(d['profiles'])=={'plant'}
    assert all(d[k]==prev[k] for k in ('settings','inputs','torch','ultralytics','valid','positive','queue'))
    a,b=[d['training']['plant-'+k] for k in ('confusers','interior')]
    assert a==prev['training']['plant-confusers']
    assert all(a[k]==b[k] for k in ('options','source','names','policy','torch','ultralytics'))
    assert b['additional_labels']==sha(Path('Reports/plant-interior-20261218/labels.zip').read_bytes())
    assert b['stats']['batches']==240 and b['stats']['parameter_changed'] and b['stats']['optimizer_steps']==240
    assert b['splits']['train']==dict(images=47,boxes=66,backgrounds=16)
    assert b['splits']['valid']==dict(images=11,boxes=15,backgrounds=1)
    models=d['profiles']['plant']
    old=prev['profiles']['plant']['confusers']['frames']
    assert len(old)==24 and len(fixed)==11
    for mode,digest in [('baseline',b['source']),('confusers',a['best']),('interior',b['best'])]:
        v=models[mode]
        assert digest==v['sha256'] and v['max_det']==8 and v['frames'].keys()==old.keys()
        sums=v['summary']={}
        for k,f in v['frames'].items():
            assert all(f[x]==old[k][x] for x in ('group','gt','image'))
            assert f['image'] not in {r['sha256'] for r in added['records']}
            if mode=='confusers':assert f==old[k]
            if mode=='baseline' and k in fixed:assert f['detections']==fixed[k]['pred']
            pred=f['detections']
            boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(c,p,*box)),index=i)
                   for i,(c,p,box) in enumerate(pred)]
            assert f['kept']==[x['index'] for x in suppress_overlaps(boxes,b['names'])]
            hits=[pred[i] for i in f['kept']]
            assert f['counts']==score(b['names'],f['gt'],pred)
            assert f['filtered']==score(b['names'],f['gt'],hits)
            stat=sums.setdefault(f['group'],Counter())
            stat.update(f['filtered']['PottedPlant'])
            if k in fixed:
                missed=set(range(len(f['gt'])))
                for _,_,rect in sorted(hits,key=lambda x:-x[1]):
                    overlap,j=max(((iou(rect,f['gt'][i][1]),i) for i in missed),default=(0,None))
                    if overlap>=.5:missed.remove(j)
                assert len(missed)==f['filtered']['PottedPlant']['fn']
                f['missedIndices']=sorted(missed)
                for i,(_,rect) in enumerate(f['gt']):
                    l,t,r,u=rect
                    if min(r-l,u-t)*640/max(fixed[k]['size'])<48:
                        stat['smallFN' if i in missed else 'smallTP']+=1
        print(mode,sums)
    out=Path('Reports/interior-fit-20261218')
    out.mkdir(exist_ok=True)
    d['independent_review']=False
    (out/'comparison.json').write_bytes((json.dumps(d,indent=2)+'\n').encode())
    # Render the same validation frames for all three models using stored router output.
    sheet=Image.new('RGB',(1200,1040),'#171c21')
    raw=Path('.codex-tmp/yolo-training/six-dev-652-20261218.zip').read_bytes()
    assert sha(raw)==b['dev']
    with ZipFile(io.BytesIO(raw)) as z:
        for j,key in enumerate(['58925193','116617715','30320997','16521592']):
            name='commons-'+key
            src=z.read('plant/valid/images/'+name+'.jpg')
            assert sha(src)==fixed['plant/'+name]['image']
            for i,m in enumerate(['baseline','confusers','interior']):
                f=models[m]['frames']['plant/'+name]
                im=Image.open(io.BytesIO(src)).convert('RGB')
                draw=ImageDraw.Draw(im)
                for _,box in f['gt']:draw.rectangle(box,outline='cyan',width=2)
                for index in f['kept']:draw.rectangle(f['detections'][index][2],outline='#ff238f',width=2)
                im.thumbnail((399,235))
                sheet.paste(im,(400*i,260*j+22))
                ImageDraw.Draw(sheet).text((400*i+4,260*j+2),key+'    '+m,fill='white')
    sheet.save('.codex-tmp/interior-comparison.jpg',quality=94)

if __name__=='__main__':main()
