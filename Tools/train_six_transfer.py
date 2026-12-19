"""Bounded developer fits only. Never load a held-out test image."""
import argparse, os, json, math, shutil, socket, zipfile, csv, sys
from pathlib import Path
from windows_statue_training_policy import TrainingGuard, RUNS, digest, host_memory, load_admission, ROOT


from train_six_dev import prepare


def prepare_716(profile):
    manifest=ROOT/'Reports/six-ready-20261219/manifest.json'
    loader=manifest.with_name('loader.json')
    pin='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
    assert digest(manifest)==pin and digest(loader)=='88fcac811d1c2b4e7d0ddb54402512cd3d96ca9a54170cf4e4ecb72fa60bb025'
    m=json.loads(manifest.read_bytes())
    validation=json.loads(loader.read_bytes())
    assert validation['manifest']==pin and validation['profiles']==m['stats']
    assert validation['status']=='DATASET_READ_ONLY_CHECKED' and not m['approved']
    folder=RUNS.parent/'datasets'/'six-candidate-dc27bb2691f4'/profile
    assert folder.resolve()==folder
    expected={k:v for k,v in m['files'].items() if k.startswith(profile+'/')}
    actual={p.relative_to(folder.parent).as_posix():digest(p) for p in folder.rglob('*') if p.is_file()}
    assert expected==actual and expected,'Dataset changed or contains stale caches'
    return folder/'data.yaml',m['classes'][profile],dict(dev_sha256=pin,profiles=m['stats'])


def main():
    parser = argparse.ArgumentParser()
    for arg in ('run-id','experiment','nonce','admission'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--epochs',type=int,required=True)
    args = parser.parse_args()
    if not __debug__: raise RuntimeError('Assertions required')
    receipt = load_admission(args.admission,args.run_id,args.nonce,os.getpid(),digest(__file__))
    experiment = args.experiment.removesuffix('-smoke')
    dining=experiment=='room-dining'
    indoor=experiment.endswith('-indoor') or dining
    candidate = experiment.endswith('-716') or indoor
    profile = 'room' if dining else experiment.removesuffix('-716').removesuffix('-indoor')
    assert profile in ('bugs','tree','pet','plant','room','statue') and args.run_id.startswith(profile+'-win-')
    assert receipt['experiment']==args.experiment and args.epochs==receipt['requested_epochs']==(1 if args.experiment.endswith('-smoke') else 20)
    run = RUNS/args.run_id
    workspace = ROOT/'.codex-tmp/yolo-training/artifacts'/args.run_id
    run.mkdir()
    workspace.mkdir(parents=True)
    report = dict(status='FAILED',accepted_for_deployment=False,experiment=args.experiment,run_id=args.run_id,
                  runner=digest(__file__),policy=digest(ROOT/'Tools/windows_statue_training_policy.py'))
    try:
        source = ROOT/'object-detection-demo/yolov8n.pt'
        assert digest(source)=='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
        load_data=prepare_716 if candidate else prepare
        if dining:
            from dining_fit import prepare_dining as load_data, indoor as indoor_dir
            report['dataset_helper']=digest(ROOT/'Tools/dining_fit.py')
        elif indoor:
            from indoor_dataset import prepare_indoor as load_data
            report['dataset_helper']=digest(ROOT/'Tools/indoor_dataset.py')
        data,names,result = load_data(profile)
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
        if candidate:
            from ultralytics.data import dataset
            dataset.NUM_THREADS=1
            def memory_cache(prefix,path,cache,version):
                cache['version']=version
            dataset.save_dataset_cache_file=memory_cache
        class LocalCallbacks:
            def run_callbacks(self, event):
                for callback in self.callbacks.get(event, []):
                    module = callback.__module__
                    if module.startswith('ultralytics.utils.events') or module.startswith('ultralytics.utils.callbacks.') and module != 'ultralytics.utils.callbacks.base':
                        continue
                    callback(self)
        class LocalTrainer(LocalCallbacks, DetectionTrainer):
            def get_dataloader(self,*args,**kwargs):
                loader=super().get_dataloader(*args,**kwargs)
                loader.pin_memory=False
                if indoor:
                    from collections import Counter
                    images=[Path(s).resolve() for s in loader.dataset.im_files]
                    split='train' if any('/train/' in p.as_posix() for p in images) else 'valid'
                    folders=[prepare_716(profile)[0].parent/split/'images']
                    if split=='train':folders.append(data.parent/'images')
                    if dining and split=='train':folders.append(indoor_dir/profile/'images')
                    assert sorted(images)==sorted(p.resolve() for folder in folders for p in folder.iterdir())
                    counts=Counter(names[int(c)] for label in loader.dataset.labels for c in label['cls'].flatten())
                    assert counts==report['splits'][split]['classes']
                    report.setdefault('loaded',{})[split]=dict(images=len(images),classes=counts)
                return loader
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
        if candidate:
            assert load_data(profile)==(data,names,result)
            if indoor:assert set(report['loaded'])=={'train','valid'}
        assert stats['batches']==math.ceil(report['splits']['train']['images']/4)*args.epochs
        assert len(stats['epochs'])==args.epochs and stats['optimizer_steps'] and stats['parameter_changed']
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


