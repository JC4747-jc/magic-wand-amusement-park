"""Paired measurements on the same development split. Never open test data."""
from train_six_transfer import prepare_716, ROOT, digest, json, math
from pathlib import Path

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
    for tag,suffix in [('prior','transfer-20261218'),('candidate','716-fit-20261219')]:
        folder=artifacts/(profile+'-win-'+suffix)
        fit=json.loads((folder/'report.json').read_bytes())
        best=folder/'best.pt'
        assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and digest(best)==fit['best']
        if tag=='prior':
            assert fit['best']==previous[profile]
            baseline=fit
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
        runs[tag]=dict(best=digest(best),classes=classes,confusion=matrix.tolist(),byImage=changes,
                       speed_ms=metrics.speed,mean=list(map(float,metrics.mean_results())))
        guard.check(force=True)
    assert runs['prior']['byImage'].keys()==runs['candidate']['byImage'].keys()
    assert prepare_716(profile)==(data,names,result)
    return dict(names=names,dev=result['dev_sha256'],valid=valid,runs=runs,confidence=threshold,
                match_iou=.5,nms_iou=.7,ap_conf=.001,axis='predicted rows, true columns, background last')

