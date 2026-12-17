"""Bounded developer fits only. Never load a held-out test image."""
import argparse, os, json, math, shutil, socket, zipfile, csv, sys
from pathlib import Path
from windows_statue_training_policy import TrainingGuard, RUNS, digest, host_memory, load_admission, ROOT


def prepare(profile):
    assert profile=='statue'
    audit=ROOT/'Reports/statue-rider-20261218/audit.json'
    assert digest(audit)=='db7b15fc135ecd207e4cf5e885d711dcf664ce5c5c6c4ce72656cbd946f3dafc'
    verified=json.loads(audit.read_bytes())
    assert not verified['training_approved'] and not verified['independent_review']
    archive=ROOT/'.codex-tmp/yolo-training/statue-rider-dev-20261218.zip'
    assert digest(archive)==verified['candidate']
    folder=RUNS.parent/'datasets'/('statue-rider-'+verified['candidate'][:12])
    names=['Statue','BronzeBeast']
    splits={}
    with zipfile.ZipFile(archive) as z:
        assert json.loads(z.read('statue/data.yaml').decode().split('names: ')[1])==names
        assert len(set(z.namelist()))==len(z.namelist())==219
        for split,n in [('train',89),('valid',20)]:
            stats=splits[split]=dict(images=n,negative=0,boxes=dict.fromkeys(names,0))
            for kind in ('images','labels'):
                base=folder/split/kind
                base.mkdir(parents=True,exist_ok=True)
                prefix=f'statue/{split}/{kind}/'
                keys=[k for k in z.namelist() if k.startswith(prefix)]
                assert len(keys)==n
                for key in keys:
                    path=base/Path(key).name
                    raw=z.read(key)
                    if not path.exists():path.write_bytes(raw)
                    assert path.read_bytes()==raw
                    if kind=='labels':
                        stats['negative']+=int(not raw.strip())
                        for line in raw.splitlines():
                            stats['boxes'][names[int(line.split()[0])]]+=1
                assert len(list(base.iterdir()))==n
            (folder/split/'labels.cache').unlink(missing_ok=True)
    data=folder/'dev.yaml'
    data.write_text(f'path: {folder.as_posix()}\ntrain: train/images\nval: valid/images\nnames: {json.dumps(names)}\n',encoding='utf8')
    return data,names,dict(dev_sha256=verified['candidate'],profiles={'statue':splits})


def main():
    parser = argparse.ArgumentParser()
    for arg in ('run-id','experiment','nonce','admission'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--epochs',type=int,required=True)
    args = parser.parse_args()
    if not __debug__: raise RuntimeError('Assertions required')
    receipt = load_admission(args.admission,args.run_id,args.nonce,os.getpid(),digest(__file__))
    profile = args.experiment.removesuffix('-smoke')
    assert profile=='statue' and args.run_id.startswith(profile+'-win-rider-')
    assert receipt['experiment']==args.experiment and args.epochs==receipt['requested_epochs']==(1 if args.experiment.endswith('-smoke') else 20)
    run = RUNS/args.run_id
    workspace = ROOT/'.codex-tmp/yolo-training/artifacts'/args.run_id
    run.mkdir()
    workspace.mkdir(parents=True)
    report = dict(status='FAILED',accepted_for_deployment=False,independent_review=False,experiment=args.experiment,run_id=args.run_id,
                  runner=digest(__file__),policy=digest(ROOT/'Tools/windows_statue_training_policy.py'))
    try:
        source = ROOT/'object-detection-demo/yolov8n.pt'
        assert digest(source)=='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
        data,names,result = prepare(profile)
        report.update(source=digest(source),dev=result['dev_sha256'],names=names,splits=result['profiles'][profile])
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
        class LocalTrainer(LocalCallbacks, DetectionTrainer):
            def preprocess_batch(self,batch):
                ids=batch['batch_idx'].reshape(-1).long()
                counts=torch.bincount(ids,minlength=batch['img'].shape[0])
                observed=report.setdefault('observed',{'images':0,'multi':0,'max_instances':0})
                observed['images']+=len(counts)
                observed['multi']+=int((counts>=2).sum())
                observed['max_instances']=max(observed['max_instances'],int(counts.max()))
                return super().preprocess_batch(batch)

            def get_dataloader(self,*args,**kwargs):
                loader=super().get_dataloader(*args,**kwargs);loader.pin_memory=False;return loader
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        assert torch.cuda.is_available()
        torch.cuda.set_per_process_memory_fraction(.55, 0); torch.cuda.reset_peak_memory_stats()
        guard = TrainingGuard(run, workspace, torch, psutil); guard.check(force=True)
        assert torch.cuda.mem_get_info()[0] >= 4*1024**3
        model = YOLO(str(source))
        assert len(model.names)==80 and model.names[0]=='person'
        stats = {'batches': 0, 'optimizer_steps': 0, 'parameter_changed': False, 'epochs': []}; initial = {}
        report['stats'] = stats
        def started(trainer):
            assert all(not p.requires_grad for p in trainer.model.model[:10].parameters())
            name, parameter = next((n,p) for n,p in trainer.model.named_parameters() if p.requires_grad and p.ndim == 4)
            initial.update(name=name, parameter=parameter, before=parameter.detach().cpu().clone()); guard.check(force=True)
        def batch(trainer):
            stats['batches'] += 1
            assert trainer.loss is None or bool(torch.isfinite(trainer.loss).all()), 'Nonfinite training loss'
            parameter = initial['parameter']
            stats['parameter_changed'] |= bool((parameter.detach().cpu()-initial['before']).abs().max() > 0)
            stats['optimizer_steps'] = max(stats['optimizer_steps'], int(trainer.optimizer.state.get(parameter, {}).get('step', 0)))
            guard.check()
        def epoch(trainer):
            values = trainer.tloss.items() if isinstance(trainer.tloss, dict) else enumerate(trainer.tloss)
            losses = {str(k): float(v.detach().cpu() if torch.is_tensor(v) else v) for k,v in values}
            assert all(math.isfinite(v) for v in losses.values())
            stats['epochs'].append({'epoch': trainer.epoch+1, 'losses': losses}); guard.check(force=True)
        model.add_callback('on_train_start', started); model.add_callback('on_train_batch_end', batch)
        model.add_callback('on_train_epoch_end', epoch); model.add_callback('on_model_save', lambda *_: guard.check(force=True))
        model.add_callback('on_val_batch_end', guard.check)
        options = dict(epochs=args.epochs,patience=args.epochs,batch=4,workers=0,device=0,cache=False,
            name='train',exist_ok=False,save=True,save_period=-1,plots=False,amp=False,optimizer='AdamW',nbs=4,
            seed=42,deterministic=True,mosaic=0,mixup=0,copy_paste=0,close_mosaic=0,compile=False,
            verbose=False,imgsz=640,freeze=10,lr0=.0005,warmup_epochs=1)
        report.update(options=options,gpu=torch.cuda.get_device_name(),torch=torch.__version__,ultralytics=ultralytics.__version__)
        model.train(trainer=LocalTrainer,data=str(data),project=str(run),**options)
        assert stats['batches']==math.ceil(report['splits']['train']['images']/4)*args.epochs
        assert len(stats['epochs'])==args.epochs and stats['optimizer_steps'] and stats['parameter_changed']
        assert report['observed']['multi']>0
        best = run/'train/weights/best.pt'
        assert list(YOLO(str(best)).names.values())==names
        target = workspace/'best.pt'
        shutil.copyfile(best,target)
        assert digest(target)==digest(best)
        with (run/'train/results.csv').open() as stream:
            metrics = list(csv.DictReader(stream))
        assert len(metrics)==args.epochs and all(math.isfinite(float(v)) for row in metrics for v in row.values())
        guard.check(force=True)
        report.update(status='CANDIDATE_TRAINED_DEVELOPMENT_ONLY',best=digest(best),metrics=metrics,
                      peak_allocated=torch.cuda.max_memory_allocated(),samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()




