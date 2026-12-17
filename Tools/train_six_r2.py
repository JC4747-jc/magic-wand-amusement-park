"""Bounded developer fits only. Never load a held-out test image."""
import hashlib
import argparse, os, json, math, shutil, socket, zipfile, csv, sys
from pathlib import Path
from windows_statue_training_policy import TrainingGuard, RUNS, digest, host_memory, load_admission, ROOT


def prepare(profile, *, bunks=False):
    assert profile in ('room','tree')
    archive=ROOT/'.codex-tmp/yolo-training/six-dev-650-r2-20261218.zip'
    pin='50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be'
    assert digest(archive)==pin
    evidence=ROOT/'Reports/six-r2-groups-20261218/check.json'
    labels=digest(evidence)
    assert labels=='1a56d23e25893ae60306dc62742da7fbee2dbc5b74f87a929172bbdf64200366'
    groups=json.loads(evidence.read_bytes())
    assert groups['archive']==pin and not groups['group_hits'] and not groups['training_approved']
    manifest=ROOT/'Reports/six-r2-20261218/manifest.json'
    assert digest(manifest)=='a3aca8b174dba750a86f3796c562709aaf97027292e67f3d062031b570d4a1bb'
    stats=json.loads(manifest.read_bytes())['stats'][profile]
    if bunks:
        assert profile=='room'
        evidence=ROOT/'Reports/room-bunks-20261218/check.json'
        labels=digest(evidence)
        assert labels=='bab188b4750b998db687a07568eabb95d7648860e6ba83cc7535a000e393010e'
        manifest=ROOT/'Reports/room-bunks-20261218/assembled.json'
        assert digest(manifest)=='8fed08388071732bb79ad23b320e4b1227b768db13e3efba1684836dfdaa020c'
        candidate=json.loads(manifest.read_bytes())
        assert candidate['parent']==pin and candidate['counts']['valid']==stats['valid']
        assert candidate['delta']==json.loads(evidence.read_bytes())['archive']
        archive=archive.with_name('room-dev-bunks-20261218.zip')
        pin=candidate['archive']
        assert digest(archive)==pin
        stats=candidate['counts']
    folder=RUNS.parent/'datasets'/('six-dev-'+pin[:12])/profile
    expected=set()
    splits={}
    result=dict(labels=labels,dev_sha256=pin,profiles={profile:splits})
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist())==len(z.NameToInfo)==(205 if bunks else 1306) and not any('/test/' in k for k in z.namelist())
        names=['Tree'] if profile=='tree' else ['chair','couch','bed','dining table']
        assert json.loads(z.read(f'{profile}/data.yaml').decode().split('names: ')[1])==names
        for split in ('train','valid'):
            n,total=stats[split]['images'],stats[split]['boxes']
            keys=sorted(k for k in z.namelist() if k.startswith(f'{profile}/{split}/images/'))
            assert len(keys)==n
            boxes=backgrounds=0
            for key in keys:
                label=key.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
                lines=z.read(label).splitlines()
                boxes+=len(lines)
                backgrounds+=int(not lines)
                for line in lines:
                    c,x,y,a,b=map(float,line.split())
                    assert c in range(len(names)) and a>0 and b>0 and x-a/2>=-1e-7 and y-b/2>=-1e-7 and x+a/2<=1.0000001 and y+b/2<=1.0000001
                for k in (key,label):
                    path=folder/k.split('/',1)[1]
                    assert path not in expected
                    expected.add(path)
                    path.parent.mkdir(parents=True,exist_ok=True)
                    if not path.exists():
                        with path.open('xb') as f:f.write(z.read(k))
                    assert path.read_bytes()==z.read(k)
            assert boxes==total
            splits[split]=dict(images=n,boxes=boxes,backgrounds=backgrounds)
    for split in ('train','valid'):
        base = folder/split
        assert sum(p.parent==base/'images' for p in expected)==result['profiles'][profile][split]['images']
        for kind in ('images','labels'):
            assert all(p in expected for p in (base/kind).iterdir())
        (base/'labels.cache').unlink(missing_ok=True)
    data = folder/'dev.yaml'
    data.write_text(f'path: {folder.as_posix()}\ntrain: train/images\nval: valid/images\nnames: {json.dumps(names)}\n',encoding='utf8')
    return data,names,result





def main():
    parser = argparse.ArgumentParser()
    for arg in ('run-id','experiment','nonce','admission'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--epochs',type=int,required=True)
    args = parser.parse_args()
    if not __debug__: raise RuntimeError('Assertions required')
    receipt = load_admission(args.admission,args.run_id,args.nonce,os.getpid(),digest(__file__))
    profile = args.experiment.removesuffix('-smoke')
    assert profile in ('room','tree') and args.run_id.startswith(profile+'-win-')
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
        data,names,result = prepare(profile,bunks=args.run_id.startswith('room-win-bunks-'))
        report.update(source=digest(source),group_audit=result['labels'],dev=result['dev_sha256'],names=names,splits=result['profiles'][profile])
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




