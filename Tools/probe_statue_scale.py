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
    assert args.run_id.startswith('six-win-scale-')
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
        groups=args.run_id.startswith('six-win-scale-groups-')
        mosaic=args.run_id.startswith(('six-win-scale-mosaic-','six-win-scale-groups-mosaic-'))
        for scene in ('statue',):
            fit = prior['fits'][scene]
            if mosaic:
                record=workspace.parent/'statue-win-mosaic-20261218/report.json'
                changed=json.loads(record.read_bytes())
                assert changed['runner']==digest(ROOT/'Tools/train_statue_mosaic.py')
                assert changed['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
                assert changed['run_id']==record.parent.name and changed['experiment']==scene
                assert all(fit[k]==changed[k] for k in ('dev','source','splits','names','policy'))
                assert changed['options']==dict(fit['options'],mosaic=.75,close_mosaic=4)
                assert len(changed['metrics'])==20 and changed['observed']['images']==1580
                report['mosaic_fit']=digest(record)
                fit=changed
            path = workspace.parent/fit['run_id']/'best.pt'
            assert digest(path)==fit['best']
            weights[scene]=fit['best']
            data,names,dev = prepare(scene)
            assert dev['dev_sha256']==fit['dev'] and set(names)==set(profiles[scene]['allowed'])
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
        cases={**{key:'train' for key in ref['multi_train']},
               **{key:'valid' for key in ref['valid']['statue']['frames']}}
        diagnostic=args.run_id.startswith('six-win-scale-overlap-')
        if groups:
            from statue_groups import prepare_cases
            audit=ROOT/'Reports/statue-groups-20261218/audit.json'
            checked=json.loads(audit.read_bytes())
            assert checked['comparisons']==8058 and checked['conflicts']==[['geo-5453542','geo-7189737','identity or source']]
            files=prepare_cases(workspace,names,report)
            for key,file in files.items():
                assert digest(file)==checked['photos'][key]['image']
            report.update(audit=digest(audit),excluded=['geo-5453542'])
            cases={key:'diagnostic' for key in files if key not in report['excluded']}
        elif diagnostic or mosaic:
            from statue_overlap_cases import prepare_cases
            files=prepare_cases(workspace,names,report)
            if diagnostic:
                cases={}
            assert not set(cases).intersection(files)
            cases.update({key:'diagnostic' for key in files})
        report.update(previous=digest(old),weight=weights['statue'],probes={})
        serial=0
        for size in ((640,) if mosaic or groups else (640,960,1280)):
            for threshold in ((.399,) if mosaic or groups else (.399,.15,.01)):
                router.config=replace(cfg,imgsz=size,conf=threshold)
                trial=report['probes'][f'{size}-{threshold}']={}
                for key,split in cases.items():
                    folder=(workspace if split=='diagnostic' else folders['statue'])/split
                    file=files[key] if split=='diagnostic' else folder/'images'/(key+'.jpg')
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
                    if not (diagnostic or mosaic or groups) and size==640 and threshold==.399:
                        before=ref['multi_train'] if split=='train' else ref['valid']['statue']['frames']
                        assert counts==before[key]['counts']
                    candidates=server.detections_from_result(raw)
                    details=[]
                    for label,box in gt:
                        overlaps=[(iou(box,[d[t] for t in ('x1','y1','x2','y2')]),d['confidence'])
                                  for d in candidates if d['class']==label]
                        details.append(dict(label=label,best_iou=max(overlaps,default=(0,0)),
                            best_matching_confidence=max((c for ov,c in overlaps if ov>=.5),default=0)))
                    trial[key]=dict(split=split,counts=counts,targets=details,raw=len(candidates),ms=elapsed)
                    if groups:
                        trial[key]['before_filter']=[(d['class'],d['confidence'],
                            [d[t] for t in ('x1','y1','x2','y2')]) for d in candidates]
                    if (diagnostic or mosaic or groups) and threshold==.399:
                        trial[key]['predictions']=preds
                    guard.check()
                guard.check(force=True)
        assert loads==[weights['statue']] and serial==(8 if groups else 26 if mosaic else 27 if diagnostic else 207)
        report.update(status='SCALE_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()

