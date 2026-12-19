"""Reload six best checkpoints on development validation images only."""
from train_six_dev import prepare, ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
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
    assert args.experiment=='six-valid' or (pair!=args.experiment and pair in ('bugs','pet','plant','statue','room','tree'))
    assert args.run_id.startswith('six-win-val-')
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
        if args.experiment!='six-valid':
            from compare_candidates_716 import compare
            report['comparison']=compare(pair,workspace.parent,run,guard,YOLO,LocalValidator)
            report.update(status='VALIDATED_DEVELOPMENT_ONLY',samples=list(guard.samples),
                          helper=digest(ROOT/'Tools/compare_candidates_716.py'))
            return
        report['profiles'] = {}
        for profile in ('bugs','plant','tree','room','pet','statue'):
            fit = workspace.parent/(profile+'-win-six-fit-20261218')
            training = json.loads((fit/'report.json').read_bytes())
            best = fit/'best.pt'
            assert training['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
            assert digest(best)==training['best'] and training['runner']==digest(ROOT/'Tools/train_six_dev.py')
            data,names,result = prepare(profile)
            model = YOLO(str(best))
            assert list(model.names.values())==names==training['names'] and training['dev']==result['dev_sha256']
            model.add_callback('on_val_batch_end',guard.check)
            metrics = model.val(validator=LocalValidator,data=str(data),split='val',device=0,
                batch=2,imgsz=416,workers=0,cache=False,plots=False,half=False,conf=.001,iou=.7,
                project=str(run),name=profile,verbose=False)
            assert list(metrics.ap_class_index)==list(range(len(names)))
            val = training['splits']['valid']
            assert list(metrics.nt_per_class)==[val['boxes'][n] for n in names]
            classes = {}
            for i,n in enumerate(names):
                values = list(map(float,metrics.class_result(i)))
                assert len(values)==4 and all(math.isfinite(v) and 0<=v<=1 for v in values)
                classes[n] = dict(zip(('precision','recall','map50','map50_95'),values))
            report['profiles'][profile] = dict(best=digest(best),classes=classes,valid=val,
                speed_ms=metrics.speed,mean=list(map(float,metrics.mean_results())))
            guard.check(force=True)
        report.update(status='VALIDATED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()

