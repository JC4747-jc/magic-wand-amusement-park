"""One-to-one reflection consistency experiment. No production changes."""
from pathlib import Path
from types import SimpleNamespace
from collections import Counter
import json, sys
from windows_statue_training_policy import ROOT,digest
from score_six_boxes import score,iou

def consistent(normal, reflected):
    pairs=sorted(((iou(a[2],b[2]),i,j) for i,a in enumerate(normal)
                  for j,b in enumerate(reflected) if a[0]==b[0]),reverse=True)
    keep=set()
    used=set()
    for overlap,i,j in pairs:
        if overlap>=.5 and i not in keep and j not in used:
            keep.add(i)
            used.add(j)
    return [a for i,a in enumerate(normal) if i in keep]

def evaluate(report,artifacts,run,guard):
    import cv2
    plan=json.loads(Path(__file__).with_name('candidate.json').read_bytes())
    service=ROOT/'object-detection-demo'
    for n,h in plan['inputs'].items():
        assert digest((ROOT/'Tools' if n=='score_six_boxes.py' else service)/n)==h
    sys.path.insert(0,str(service))
    import tcp_server as server
    cfg=server.InferenceConfig('cuda:0',False,640,.399,.7,1)
    best=ROOT/'.codex-tmp/yolo-training/artifacts/bugs-win-positive-20261221-r1/best.pt'
    assert digest(best)=='863d2a49d253afa1eaff4bfa756f6fdf9e680b3e7ef0311c0092066d4e495d19'
    settings=json.loads((service/'scene_profiles.json').read_bytes())['bugs']
    if run.name.endswith('-dedup'):
        settings.update(json.loads(Path(__file__).with_name('bugs-overlay.json').read_bytes()))
        assert settings['deduplicate_overlaps'] is True
    temp=run/'test.json'
    temp.write_text(json.dumps({'bugs':dict(settings,weights=str(best),validation='DEV_ONLY')}))
    router=server.SceneRouter(None,run/'inactive.pt',temp,server.run_yolo_predict,
                              server.detections_from_result,cfg,cfg.device)
    names=['Cockroach','Spider']
    totals={}
    frames={}
    for idx,item in enumerate(plan['items']):
        p=Path(item['source'])
        assert digest(p)==item['image']
        im=cv2.imread(str(p))
        h,w=im.shape[:2]
        if item['split']=='dev':
            truth=item['truth']
        else:
            labels=p.parent.parent/'labels'/p.with_suffix('.txt').name
            assert digest(labels)==item['label']
            truth=[]
            for line in labels.read_text().splitlines():
                c,x,y,a,b=map(float,line.split())
                truth.append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
        results=[]
        for flip in (0,1):
            guard.check(force=True)
            router.trackers.clear()
            response,_=router.infer(SimpleNamespace(image=cv2.flip(im,1) if flip else im,scene='bugs',frame_id=idx*2+flip+1))
            assert response['status']=='OK' and response['weights_sha256']==digest(best)
            pred=[]
            for det in response['detections']:
                x,y,r,s=det['bbox']
                pred.append([det['class'],det['confidence'],[w-r,y,w-x,s] if flip else [x,y,r,s]])
            results.append(pred)
        normal,mirror=results
        counts={}
        for mode,boxes in [('normal',normal),('consistent',consistent(normal,mirror))]:
            counts[mode]=score(names,truth,[b for b in boxes if b[1]>=.5])
            total=totals.setdefault(item['split']+'-'+mode,Counter())
            for c in counts[mode].values():total.update(c)
        frames[p.stem]=dict(normal=normal,mirror=mirror,truth=truth,counts=counts,split=item['split'])
    assert len(frames)==30
    report.update(frames=frames,totals=totals,weights=digest(best),experiment=digest(Path(__file__)))

