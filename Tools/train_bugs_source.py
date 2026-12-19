"""Bounded developer fits only. Never load a held-out test image."""
import argparse, os, json, math, shutil, socket, zipfile, csv, sys
from pathlib import Path
from windows_statue_training_policy import TrainingGuard, RUNS, digest, host_memory, load_admission, ROOT


from bugs_source_candidate import build, target as dataset_root, sha, canonical
from check_bugs_source import check


def prepare_lists():
    assert check("six-win-val-bugs-source-20261219-r1") == "1495f631d3054baa239bb65898bc00678143448ef6c8d198332a2cbe2a3d8a60"
    record = build()
    assert sha(canonical(record)) == "98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c"
    return dataset_root.parent / record["folder"] / "bugs.yaml", record


def main():
    parser = argparse.ArgumentParser()
    for arg in ('run-id','experiment','nonce','admission'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--epochs',type=int,required=True)
    args = parser.parse_args()
    if not __debug__: raise RuntimeError('Assertions required')
    receipt = load_admission(args.admission,args.run_id,args.nonce,os.getpid(),digest(__file__))
    experiment = args.experiment.removesuffix('-smoke')
    assert experiment=='bugs-source' and args.run_id.startswith('bugs-win-source-')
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
        data,record = prepare_lists()
        names = json.loads(data.read_bytes())["names"]
        report.update(source=digest(source),dev=sha(canonical(record)),names=names,
                      dataset_helper=digest(ROOT/'Tools/bugs_source_candidate.py'))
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
        from ultralytics.data import dataset
        dataset.NUM_THREADS=1
        def memory_cache(prefix,path,cache,version):
            cache['version']=version
        def fresh_scan(*args,**kwargs):
            raise FileNotFoundError("Fresh scan required")
        dataset.load_dataset_cache_file=fresh_scan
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
                from collections import Counter
                mode=kwargs.get("mode",args[3] if len(args)>3 else "train")
                assert mode in ("train","val")
                split="train" if mode=="train" else "valid"
                ds=loader.dataset
                rows=[r for r in record["records"] if r[1]==split]
                expected={k:(image,label) for k,_,image,label in rows}
                assert len(ds.im_files)==len(ds.labels)==len(expected)
                # Rectangular validation sorts im_files and labels, but not label_files.
                paths={Path(p) for p in ds.label_files}
                assert len(paths)==len(expected)
                for path, raw in zip(ds.im_files,ds.labels,strict=True):
                    key="bugs/"+Path(path).stem
                    assert Path(path).parent==dataset_root/"bugs"/split/"images"
                    assert raw["im_file"]==path
                    label=dataset_root/"bugs"/split/"labels"/(Path(path).stem+".txt")
                    paths.remove(label)
                    assert expected.pop(key)==(digest(Path(path)),digest(Path(label)))
                    truth=np.array([[float(x) for x in line.split()] for line in Path(label).read_text().splitlines()],
                                   dtype=np.float32).reshape(-1,5)
                    assert np.array_equal(truth,np.concatenate((raw["cls"],raw["bboxes"]),axis=1)), key
                counts=Counter(names[int(c)] for item in ds.labels for c in item["cls"].flatten())
                assert not paths and not expected and counts==record["boxes"][split]
                report.setdefault("loaded",{})[split]=dict(images=len(rows),classes=counts,
                    membership=sha(canonical(sorted(rows))))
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
        assert prepare_lists()==(data,record)
        assert set(report["loaded"])=={"train","valid"}
        assert stats['batches']==math.ceil(record['count']['train']/4)*args.epochs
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
