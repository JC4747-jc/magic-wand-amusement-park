"""Probe size and threshold effects without changing the service defaults."""
from train_six_dev import prepare, ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
import time, sys, statistics
from types import SimpleNamespace
from score_six_boxes import score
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
    assert args.experiment==receipt['experiment']=='six-scale' and args.epochs==receipt['requested_epochs']==0
    assert args.run_id.startswith('six-win-scale-diverse-')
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
        import cv2
        from ultralytics.utils import YAML, events
        assert torch.__version__ == '2.14.1+cu126' and ultralytics.__version__ == '8.4.212'
        settings.update({k: False for k in ('sync','clearml','comet','dvc','mlflow','raytune','tensorboard','wandb') if k in settings})
        events.events.enabled = False
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        assert torch.cuda.is_available()
        torch.cuda.set_per_process_memory_fraction(.55, 0); torch.cuda.reset_peak_memory_stats()
        guard = TrainingGuard(run, workspace, torch, psutil); guard.check(force=True)
        assert torch.cuda.mem_get_info()[0] >= 4*1024**3
        service = ROOT/'object-detection-demo'
        sys.path.insert(0,str(service))
        import tcp_server as server
        cfg = server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
        assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
        prod = service/'scene_profiles.json'
        profiles = json.loads(prod.read_bytes())
        evidence = ROOT/'Reports/transfer-six-20261218/evidence.json'
        assert digest(evidence)=='5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4'
        prior = json.loads(evidence.read_bytes())
        selected = {}
        folders = {}
        weights = {}
        report.update(evidence=digest(evidence),inputs={p.name:digest(p) for p in
            [prod,*[service/(m+'.py') for m in ('tcp_server','scene_router','scene_protocol','discovery','model_artifact','detector_config')]]})
        for scene in ('statue',):
            base=prior['fits'][scene]
            record=workspace.parent/'statue-win-rider-20261218/report.json'
            fit=json.loads(record.read_bytes())
            assert fit['runner']==digest(ROOT/'Tools/train_statue_rider.py')
            assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
            assert fit['run_id']==record.parent.name and fit['experiment']==scene
            assert all(fit[k]==base[k] for k in ('source','names','policy','options'))
            assert fit['splits']['valid']=={k:v for k,v in base['splits']['valid'].items() if k!='alias_count'}
            import zipfile
            parent=workspace.parent.parent
            archive=parent/'statue-rider-dev-20261218.zip'
            assert digest(archive)==fit['dev']
            with zipfile.ZipFile(parent/'six-dev-20261218.zip') as olddev, zipfile.ZipFile(archive) as newdev:
                keys=lambda z:{k for k in z.namelist() if k.startswith('statue/valid/')}
                assert keys(olddev)==keys(newdev) and len(keys(olddev))==40
                assert all(olddev.read(k)==newdev.read(k) for k in keys(olddev))
            assert len(fit['metrics'])==20 and fit['observed']['images']==1780
            report['rider_fit']=digest(record)
            model=base if '-base-' in args.run_id else fit
            path = workspace.parent/model['run_id']/'best.pt'
            assert digest(path)==model['best']
            weights[scene]=model['best']
            data,names,dev = prepare(scene)
            assert dev['dev_sha256']==base['dev'] and set(names)==set(profiles[scene]['allowed'])
            from train_statue_rider import prepare as expanded
            data,expanded_names,info=expanded(scene)
            assert expanded_names==names and info['dev_sha256']==fit['dev']
            folders[scene]=data.parent
            selected[scene]=dict(profiles[scene],weights=str(path),validation='DEV_REPLAY_ONLY',deduplicate_overlaps=True)
        config=run/'profiles.json'
        config.write_text(json.dumps(selected))
        loads=[]
        def loader(path):
            loads.append(digest(path))
            return YOLO(str(path))
        router=server.SceneRouter(None,run/'inactive.pt',config,server.run_yolo_predict,
            server.detections_from_result,cfg,cfg.device,loader=loader)
        from dataclasses import replace
        from score_six_boxes import iou
        old=ROOT/'Reports/six-win-overlap-20261218-3/evidence.json'
        assert digest(old)=='cce64689c6d72ede2ef9501e00d44a059327f63dcb7f0d25b411c262843aa96f'
        ref=json.loads(old.read_bytes())
        assert report['inputs']==ref['inputs']
        cases={p.stem:split for split in ('train','valid')
               for p in sorted((folders['statue']/split/'images').glob('*.jpg'))}
        assert len(cases)==109
        from statue_diversity import select
        report.update(selector=digest(ROOT/'Tools/statue_diversity.py'),scorer=digest(ROOT/'Tools/score_six_boxes.py'))
        import statue_groups, statue_overlap_cases
        audit=ROOT/'Reports/statue-rider-20261218/audit.json'
        assert digest(audit)=='db7b15fc135ecd207e4cf5e885d711dcf664ce5c5c6c4ce72656cbd946f3dafc'
        checked=json.loads(audit.read_bytes())
        assert checked['candidate']==fit['dev']
        report.update(audit=digest(audit),excluded=['geo-5453542'],adapters={})
        files={}
        for section,adapter in [('overlap',statue_overlap_cases),('groups',statue_groups)]:
            meta=report['adapters'][section]={}
            paths=adapter.prepare_cases(workspace/section,names,meta)
            for key,file in paths.items():
                assert digest(file)==checked['photos'][key]['image'] and key not in cases
                if key not in report['excluded']:
                    cases[key]=section
                    files[key]=file
        report.update(previous=digest(old),weight=weights['statue'],probes={})
        serial=0
        for size in (640,960):
            for threshold in ((.399,.15,.01) if size==640 else (.399,)):
                router.config=replace(cfg,imgsz=size,conf=threshold)
                assert selected['statue'].get('confidence',threshold)==threshold
                trial=report['probes'][f'{size}-{threshold}']={}
                for key,split in cases.items():
                    folder=workspace/split/'diagnostic' if key in files else folders['statue']/split
                    file=files[key] if key in files else folder/'images'/(key+'.jpg')
                    image=cv2.imread(str(file))
                    h,w=image.shape[:2]
                    gt=[]
                    for line in (folder/'labels'/(key+'.txt')).read_text().splitlines():
                        k,x,y,bw,bh=map(float,line.split())
                        gt.append((names[int(k)],[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]))
                    serial+=1
                    router.trackers.clear()
                    start=time.perf_counter()
                    response,raw=router.infer(SimpleNamespace(scene='statue',image=image,frame_id=serial))
                    assert response['status']=='OK' and response['weights_sha256']==weights['statue']
                    assert max(router.models[path.resolve()]['model'].predictor.imgsz)==size
                    preds=[(d['class'],d['confidence'],d['bbox']) for d in response['detections']]
                    elapsed=(time.perf_counter()-start)*1000
                    assert all(c>=threshold for _,c,_ in preds)
                    counts=score(names,gt,preds)
                    candidates=server.detections_from_result(raw)
                    details=[]
                    for label,box in gt:
                        overlaps=[(iou(box,[d[t] for t in ('x1','y1','x2','y2')]),d['confidence'])
                                  for d in candidates if d['class']==label]
                        details.append(dict(label=label,best_iou=max(overlaps,default=(0,0)),
                            best_matching_confidence=max((c for ov,c in overlaps if ov>=.5),default=0)))
                    trial[key]=dict(split=split,counts=counts,targets=details,raw=len(candidates),ms=elapsed)
                    trial[key]['before_filter']=[(d['class'],d['confidence'],
                            [d[t] for t in ('x1','y1','x2','y2')]) for d in candidates]
                    before=trial[key]['before_filter']
                    assert all(d in before for d in preds)
                    picked=select(before,preds)
                    trial[key].update(predictions=preds,truth=gt,image=digest(file),
                                      alternative=picked,alternative_counts=score(names,gt,picked))
                    guard.check()
                guard.check(force=True)
        assert loads==[weights['statue']] and serial==480
        report.update(status='SCALE_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()



