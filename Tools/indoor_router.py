"""Compare held photos via the project SceneRouter with unchanged model files."""
from windows_statue_training_policy import ROOT,digest
from score_six_boxes import score
from types import SimpleNamespace
from pathlib import Path
from collections import Counter
import json,math,gc

pins={'room':'c9d1bd3be91674052672ccf85b01136d03378d909a3a6135bbd4d2f1cca01bca',
      'plant':'2ed01f966f1fe77f13fbe6aaef59866ffbf7383cafc44b81943ecdd099a8ddd0'}
default='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
binding=ROOT/'Reports/indoor-hard-20261219/binding.json'
pin='1ca2c23716444edbf6d171f2d42871ae8e73fd9292bb1348776550f0527baf07'

def inputs():
    assert digest(binding)==pin
    doc=json.loads(binding.read_bytes())
    assert not doc['approved'] and digest(binding.with_name('labels.zip'))==doc['labels']
    assert len(doc['records'])==8 and all(r['status']=='held' for r in doc['records'])
    return doc['records']

def models(p,base,prod):
    prior=ROOT/('Reports/'+p+'-716-results-20261219/comparison.json')
    assert digest(prior)==pins[p]
    yield 'configured',prod.parent/'yolov8n.pt',default
    for tag,v in json.loads(prior.read_bytes())['comparison']['runs'].items():
        folder=base/v['trainingRun']
        assert digest(folder/'report.json')==v['trainingReport']
        yield tag,folder/'best.pt',v['best']

def evaluate(report,server,profiles,prod,base,run,cfg,guard):
    import cv2,torch
    records=inputs()
    report.update(binding=pin,comparisons=pins,profiles={})
    for p in pins:
        names=profiles[p]['allowed']
        assert profiles[p]['max_det']==8 and profiles[p]['weights']=='yolov8n.pt'
        group=report['profiles'][p]={}
        for tag,path,h in models(p,base,prod):
            assert digest(path)==h
            for limit in ([8,32] if p=='room' else [8]):
                guard.check(force=True)
                mode=tag+('-32' if limit==32 else '')
                config=prod
                if mode!='configured':
                    config=run/(p+'-'+mode+'.json')
                    config.write_text(json.dumps({p:dict(profiles[p],weights=str(path),max_det=limit,validation='DEV_ONLY')}))
                router=server.SceneRouter(None,run/'inactive.pt',config,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                frames={}
                totals={n:Counter() for n in names}
                for i,r in enumerate(records):
                    if p not in r['targets']:continue
                    s=r['source']
                    image=ROOT/s['path']
                    assert digest(image)==s['sha256']
                    im=cv2.imread(str(image))
                    assert list(im.shape[:2][::-1])==s['size']
                    response,_=router.infer(SimpleNamespace(image=im,scene=p,frame_id=i+1))
                    assert response['status']=='OK' and response['weights_sha256']==h
                    pred=[[d['class'],d['confidence'],d['bbox']] for d in response['detections']]
                    assert len(pred)<=limit and all(n in names and cfg.conf<=c<=1 and all(map(math.isfinite,b)) for n,c,b in pred)
                    counts=score(names,r['targets'][p]['gt'],pred)
                    for n in names:totals[n].update(counts[n])
                    frames[r['group']]=dict(image=s['sha256'],label=r['targets'][p]['label'],pred=pred,counts=counts)
                    guard.check()
                group[mode]=dict(best=h,limit=limit,classes=totals,frames=frames)
                del router,_
                gc.collect()
                torch.cuda.empty_cache()
