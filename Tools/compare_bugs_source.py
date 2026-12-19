"""Paired validation of three fixed insect fits on the same development set."""
from train_six_dev import ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
import argparse, json, os, socket, math
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    for arg in ('run-id','experiment','nonce','admission'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--epochs',type=int,required=True)
    args = parser.parse_args()
    if not __debug__: raise RuntimeError('Assertions required')
    receipt = load_admission(args.admission,args.run_id,args.nonce,os.getpid(),digest(__file__))
    assert args.experiment==receipt['experiment'] and args.epochs==receipt['requested_epochs']==0
    pair=args.experiment.removeprefix('compare716-')
    assert args.experiment=='compare716-bugs' and args.run_id.startswith('six-win-val-sourcebugs-')
    run = RUNS/args.run_id
    workspace = ROOT/'.codex-tmp/yolo-training/artifacts'/args.run_id
    run.mkdir()
    workspace.mkdir(parents=True)
    report = dict(status='FAILED',accepted_for_deployment=False,experiment=args.experiment,run_id=args.run_id,
                  runner=digest(__file__),policy=digest(ROOT/'Tools/windows_statue_training_policy.py'))
    try:
        assert host_memory() >= 6*1024**3, 'Need 6 GiB host RAM before CUDA imports/warmup'
        os.environ['YOLO_OFFLINE'] = 'true'
        os.environ['YOLO_CONFIG_DIR'] = str(run/'config')
        os.environ['TORCH_HOME'] = str(run/'torch-home')
        os.environ['CUBLAS_WORKSPACE_CONFIG'] = ':4096:8'
        os.environ['OMP_NUM_THREADS'] = '1'
        os.environ['MKL_NUM_THREADS'] = '1'
        def no_network(*args, **kwargs):
            raise RuntimeError('Network disabled in the bounded training experiment')
        socket.create_connection = no_network
        socket.socket.connect = no_network
        socket.socket.connect_ex = no_network
        import psutil
        import numpy as np
        import torch
        import ultralytics
        from ultralytics import YOLO, settings
        from ultralytics.models.yolo.detect import DetectionTrainer, DetectionValidator
        from ultralytics.utils import YAML, events
        assert torch.__version__ == '2.14.1+cu126' and ultralytics.__version__ == '8.4.212'
        settings.update({k: False for k in ('sync','clearml','comet','dvc','mlflow','raytune','tensorboard','wandb') if k in settings})
        events.events.enabled = False
        class LocalCallbacks:
            def run_callbacks(self, event):
                for callback in self.callbacks.get(event, []):
                    module = callback.__module__
                    if module.startswith('ultralytics.utils.events') or module.startswith('ultralytics.utils.callbacks.') and module != 'ultralytics.utils.callbacks.base':
                        continue
                    callback(self)
        class LocalValidator(LocalCallbacks, DetectionValidator):
            pass
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        assert torch.cuda.is_available()
        torch.cuda.set_per_process_memory_fraction(.55, 0); torch.cuda.reset_peak_memory_stats()
        guard = TrainingGuard(run, workspace, torch, psutil); guard.check(force=True)
        assert torch.cuda.mem_get_info()[0] >= 4*1024**3
        from check_bugs_fit import validate
        validate("bugs-win-source-20261219-r1", False)
        helper = ROOT/"Tools/compare_candidates_716.py"
        assert digest(helper) == "7f92963d39a74a27f85bf95b6cb1a800155074fc6539b8c40f0c9c5f4a83ba9e"
        report['comparison']=compare(pair,workspace.parent,run,guard,YOLO,LocalValidator)
        report.update(status='VALIDATED_DEVELOPMENT_ONLY', samples=list(guard.samples),
                      helper=digest(helper), torch=torch.__version__, ultralytics=ultralytics.__version__)
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


def compare(profile,artifacts,run,guard,YOLO,validator):
    from ultralytics.data import dataset
    dataset.NUM_THREADS=1
    def cache_in_memory(prefix,path,cache,version):
        cache['version']=version
    dataset.save_dataset_cache_file=cache_in_memory
    from compare_candidates_716 import replay, prepare_716
    def fresh_scan(*args, **kwargs):
        raise FileNotFoundError("Require fresh labels")
    dataset.load_dataset_cache_file=fresh_scan
    data,names,result=prepare_716(profile)
    valid=result['profiles'][profile]['valid']
    threshold=.399
    runs={}
    checkpoints = {
        "prior": ("transfer-20261218","f020ff44eccaf9ec7076df5c3b0d61279947f0b858ba3667df1d82a6dfb8c890"),
        "candidate": ("716-fit-20261219","71431d1eef6f1f878d61e6267bb85a1f60520f36b1df9faf51e8c7fd0f4b54b2"),
        "isolated": ("source-20261219-r1","005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe")
    }
    assert names==["Cockroach","Spider"] and valid["images"]==16
    for tag,(suffix,pin) in checkpoints.items():
        folder=artifacts/(profile+'-win-'+suffix)
        fit=json.loads((folder/'report.json').read_bytes())
        best=folder/'best.pt'
        assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and digest(best)==fit['best']==pin
        if tag=='prior':
            baseline=fit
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
    return dict(names=names,dev=result['dev_sha256'],valid=valid,runs=runs,confidence=threshold,
                match_iou=.5,nms_iou=.7,ap_conf=.001,axis='predicted rows, true columns, background last')



if __name__=='__main__':
    main()
