"""Paired measurements on the same development split. Never open test data."""
from train_six_transfer import prepare_716, ROOT, digest, json, math
from pathlib import Path

def verify_pose(data, archive):
    from zipfile import ZipFile
    from hashlib import sha256
    pin='2e5b59364d198ac5ef99ac08fb4120ac4e767c6882f8437b15f1a2413d6aa0f5'
    assert digest(archive)==pin
    counts={}
    with ZipFile(archive) as z:
        for split,count in [('train',106),('valid',20)]:
            files=sorted((data.parent/split/'images').glob('*'))
            keys=[p.relative_to(data.parent.parent).as_posix() for p in files]
            assert len(keys)==count and keys==sorted(k for k in z.namelist() if k.startswith('statue/'+split+'/images/'))
            for p,key in zip(files,keys):
                assert digest(p)==sha256(z.read(key)).hexdigest()
                label=Path(key.replace('/images/','/labels/')).with_suffix('.txt')
                def rows(content):
                    return sorted(tuple(map(float,line.split())) for line in content.splitlines())
                old,new=rows(z.read(label.as_posix())),rows((data.parent.parent/label).read_bytes())
                assert len(old)==len(new)
                assert all(len(a)==len(b)==5 and all(abs(x-y)<=1e-6 for x,y in zip(a,b)) for a,b in zip(old,new))
            counts[split]=count
    return dict(archive=pin,counts=counts,tolerance=1e-6)

def replay(profile, data, names, best, run, guard, expected):
    import cv2, sys
    from types import SimpleNamespace
    from score_six_boxes import score
    service=ROOT/'object-detection-demo'
    if str(service) not in sys.path:
        sys.path.insert(0,str(service))
    import tcp_server as server
    cfg=server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
    assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
    prod=service/'scene_profiles.json'
    settings=json.loads(prod.read_bytes())[profile]
    temp=run/(best.parent.name+'.json')
    temp.write_text(json.dumps({profile:dict(settings,weights=str(best),validation='DEV_ONLY')}))
    router=server.SceneRouter(None,run/'inactive.pt',temp,server.run_yolo_predict,
                              server.detections_from_result,cfg,cfg.device)
    frames={}
    totals={n:dict(tp=0,fp=0,fn=0) for n in names}
    for i,p in enumerate(sorted((data.parent/'valid/images').iterdir())):
        assert p.stem in expected and p.stem not in frames
        im=cv2.imread(str(p))
        h,w=im.shape[:2]
        truth=[]
        for line in (data.parent/'valid/labels'/(p.stem+'.txt')).read_text().splitlines():
            c,x,y,a,b=map(float,line.split())
            truth.append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
        response,_=router.infer(SimpleNamespace(image=im,scene=profile,frame_id=i+1))
        assert response['status']=='OK' and response['weights_sha256']==digest(best)
        pred=[[d['class'],d['confidence'],d['bbox']] for d in response['detections']]
        assert len(pred)<=settings['max_det'] and all(n in names and cfg.conf<=s<=1 for n,s,_ in pred)
        counts=score(names,truth,pred)
        for n in names:
            for k,v in counts[n].items():
                totals[n][k]+=v
        frames[p.stem]=dict(image=digest(p),truth=truth,detections=pred,counts=counts)
        guard.check()
    assert frames.keys()==expected.keys()
    return dict(frames=frames,classes=totals,max_det=settings['max_det'],inputs={p.name:digest(p) for p in
        [prod,Path(__file__).with_name('score_six_boxes.py'),*[service/(m+'.py') for m in
        ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})

previous={
    "pet": "ecb38437e6fd5827a6f486607b60b8ab4c5d0ae422597b3b7e73d1a7c038e968",
    "room": "12ff2f078326713f441e79d355c2afb50c1d071df68f176d3da28428227c5902",
    "bugs": "f020ff44eccaf9ec7076df5c3b0d61279947f0b858ba3667df1d82a6dfb8c890",
    "statue": "a5e5a027f8927c381f485deab20b34825e94386746b883063a07c80ce2a295b2",
    "tree": "25da06d3524c7e721e467f3de057a82af9036111a6a4ecafc8584310904ce78d",
    "plant": "e70b639af6a7eb35c68b15e7aee2119bb057ddfd40788028b779ff2a964b3491"
}

def compare(profile,artifacts,run,guard,YOLO,validator):
    from ultralytics.data import dataset
    dataset.NUM_THREADS=1
    def cache_in_memory(prefix,path,cache,version):
        cache['version']=version
    dataset.save_dataset_cache_file=cache_in_memory
    data,names,result=prepare_716(profile)
    valid=result['profiles'][profile]['valid']
    threshold=.399
    runs={}
    r2={
        'room':'2195c32295a09153d8502c250c0f9e26d8754cf43cfe38cfc6224b5baeb47b91',
        'tree':'e5bd1fb249efc881e5788f8d7e4d46e629956de0eb2a03988d19f81d882c5432',
    }
    historical={
        'pet':{'occlusion':'1d46bd0234f6e8394934c111da0d683296fceade8a66b38ac39bfd4264267fa0'},
        'statue':{'rider':'806bb93af41e8201ae9d19d798c4b1c566eac4962deaf21786c52ffbe9c878aa',
                  'pack':'15c86fc92424361a262bab3ea11e8a963f516e442ce490bd980b0f81eb739ce2'},
        'tree':{'confusers':'e5c3d3e1444d07a58bb3535901fc74a3eabf5c50d6611f15e88102d2f224e70d'},
        'plant':{'confusers':'57ee2a816bd820885ba8ea8d99683630879efa9ccb91bd503a7e1204cc2e1b8c',
                 'interior':'c63b5896562d99de51a53a5a486a7c6c6de84f09ee70e05e3e0260a9b074750f'}
    }.get(profile,{})
    checkpoints=[('prior','transfer-20261218'),('candidate','716-fit-20261219')]
    reuse=None
    if profile=='statue':
        reuse=verify_pose(data,artifacts.parent/'statue-pose-dev-20261218.zip')
        checkpoints[1]=('candidate','pose-20261218')
    checkpoints.extend((tag,tag+('-20261218' if reuse else '-20261218-1')) for tag in historical)
    if profile in r2:
        checkpoints.append(('r2','r2-20261218-1'))
    for tag,suffix in checkpoints:
        folder=artifacts/(profile+'-win-'+suffix)
        fit=json.loads((folder/'report.json').read_bytes())
        best=folder/'best.pt'
        assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and digest(best)==fit['best']
        if tag=='prior':
            assert fit['best']==previous[profile]
            baseline=fit
        elif tag=='candidate' and reuse:
            assert fit['best']=='ecf65a2cc7b72431dc492b31a07ec1c3ec810ce76f694da4e176db0c0448bc32'
            assert fit['dev']==reuse['archive'] and fit['options']==baseline['options'] and fit['source']==baseline['source']
        elif tag in historical:
            assert fit['best']==historical[tag]
            assert fit['options']==baseline['options'] and fit['source']==baseline['source']
        elif tag=='r2':
            assert fit['best']==r2[profile] and fit['dev']=='50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be'
            assert fit['options']==baseline['options'] and fit['source']==baseline['source']
        else:
            assert fit['runner']==digest(ROOT/'Tools/train_six_transfer.py')
            assert fit['dev']==result['dev_sha256'] and fit['experiment']==profile+'-716'
            assert fit['options']==baseline['options'] and fit['source']==baseline['source']
        changes={}
        class PairedValidator(validator):
            def update_metrics(self,preds,batch):
                for i,pred in enumerate(preds):
                    before=self.confusion_matrix.matrix.copy()
                    self.confusion_matrix.process_batch(self._prepare_pred(pred),self._prepare_batch(i,batch),
                                                        conf=threshold,iou_thres=.5)
                    stem=Path(batch['im_file'][i]).stem
                    assert stem not in changes
                    changes[stem]=(self.confusion_matrix.matrix-before).astype(int).tolist()
                super().update_metrics(preds,batch)
        model=YOLO(str(best))
        assert list(model.names.values())==names==fit['names']
        model.add_callback('on_val_batch_end',guard.check)
        metrics=model.val(validator=PairedValidator,data=str(data),split='val',device=0,
            batch=2,imgsz=640,workers=0,cache=False,plots=False,half=False,conf=.001,iou=.7,
            project=str(run),name=tag,verbose=False)
        assert list(metrics.ap_class_index)==list(range(len(names)))
        counts=[valid['classes'][n] for n in names]
        matrix=metrics.confusion_matrix.matrix.astype(int)
        assert list(metrics.nt_per_class)==counts==matrix.sum(axis=0)[:-1].tolist()
        assert len(changes)==valid['images']
        classes={}
        for i,n in enumerate(names):
            values=list(map(float,metrics.class_result(i)))
            assert len(values)==4 and all(math.isfinite(v) and 0<=v<=1 for v in values)
            classes[n]=dict(zip(('precision','recall','map50','map50_95'),values))
        runs[tag]=dict(best=digest(best),trainingReport=digest(folder/'report.json'),trainingRun=folder.name,
                       classes=classes,confusion=matrix.tolist(),byImage=changes,
                       speed_ms=metrics.speed,mean=list(map(float,metrics.mean_results())))
        del model
        runs[tag]['router']=replay(profile,data,names,best,run,guard,changes)
        guard.check(force=True)
    assert all(v['byImage'].keys()==runs['candidate']['byImage'].keys() for v in runs.values())
    assert prepare_716(profile)==(data,names,result)
    return dict(names=names,dev=result['dev_sha256'],valid=valid,runs=runs,confidence=threshold,reuse=reuse,
                match_iou=.5,nms_iou=.7,ap_conf=.001,axis='predicted rows, true columns, background last')

