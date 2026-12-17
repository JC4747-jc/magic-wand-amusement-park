"""Reload six best checkpoints on development validation images only."""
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
    assert args.experiment==receipt['experiment']=='six-compare' and args.epochs==receipt['requested_epochs']==0
    assert args.run_id.startswith('six-win-compare-')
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
        fits = ROOT/'Reports/dev-audit-20261218/fits.json'
        assert digest(fits)=='1c3f98755b9f9951cb1648aeec4181a825b090bd98b68b7ebc6e12730f104aea'
        sources = json.loads(fits.read_bytes())['fits']
        if args.run_id.startswith('six-win-compare-transfer-'):
            profile = args.run_id.split('-')[4]
            original = sources[profile]
            train_id = profile+'-win-transfer-20261218'
            checkpoint = workspace.parent/train_id/'report.json'
            fit = json.loads(checkpoint.read_bytes())
            assert fit['run_id']==train_id and fit['experiment']==profile
            assert fit['runner']==digest(ROOT/'Tools/train_six_transfer.py')
            assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not fit['accepted_for_deployment']
            assert all(fit[k]==original[k] for k in ('names','source','dev','splits','policy'))
            assert fit['options']['imgsz']==640 and len(fit['metrics'])==20
            report['transfer_fit']=digest(checkpoint)
            sources = {profile:fit}
        report.update(profiles={},settings=vars(cfg),source=digest(fits),gpu=torch.cuda.get_device_name(),
            inputs={p.name:digest(p) for p in [prod,Path(__file__).with_name('score_six_boxes.py'),
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        assert digest(prod)=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        for profile,fit in sources.items():
            data,names,result = prepare(profile)
            assert fit['dev']==result['dev_sha256'] and set(names)==set(profiles[profile]['allowed'])
            candidate = workspace.parent/fit['run_id']/'best.pt'
            assert digest(candidate)==fit['best']
            dev = run/(profile+'.json')
            dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(candidate),validation='DEV_ONLY')}))
            entry = report['profiles'][profile] = {}
            for mode,path in [('baseline',prod),('candidate',dev)]:
                configured = profiles[profile]['weights']
                if mode=='baseline' and configured:
                    assert digest(service/configured)==fit['source']
                router = server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                frames = {}
                totals = {n:dict(tp=0,fp=0,fn=0) for n in names}
                times = []
                for index,p in enumerate(sorted((data.parent/'valid/images').iterdir())):
                    im = cv2.imread(str(p))
                    h,w = im.shape[:2]
                    gt = []
                    for line in (p.parent.parent/'labels'/(p.stem+'.txt')).read_text().splitlines():
                        k,x,y,bw,bh = map(float,line.split())
                        gt.append((names[int(k)],[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]))
                    start = time.perf_counter()
                    response,_ = router.infer(SimpleNamespace(image=im,scene=profile,frame_id=index+1))
                    times.append((time.perf_counter()-start)*1000)
                    if mode=='baseline' and not configured:
                        assert response['status'].startswith('SCENE_NOT_CONFIGURED') and not response['detections']
                        entry[mode] = dict(status=response['status'])
                        break
                    assert response['status']=='OK',response['status']
                    assert response['weights_sha256']==fit['best' if mode=='candidate' else 'source']
                    predictions = [(d['class'],d['confidence'],d['bbox']) for d in response['detections']]
                    assert all(c>=cfg.conf and math.isfinite(c) for _,c,_ in predictions)
                    assert len(predictions)<=profiles[profile]['max_det']
                    counts = score(names,gt,predictions)
                    for name,values in counts.items():
                        for key,value in values.items():
                            totals[name][key]+=value
                    frames[p.stem] = dict(image=digest(p),detections=predictions,counts=counts)
                    guard.check()
                else:
                    assert len(frames)==fit['splits']['valid']['images']
                    assert {n:v['tp']+v['fn'] for n,v in totals.items()}==fit['splits']['valid']['boxes']
                    entry[mode] = dict(status='OK',sha256=response['weights_sha256'],max_det=profiles[profile]['max_det'],
                        first_ms=times[0],median_rest_ms=statistics.median(times[1:]),classes=totals,frames=frames)
                del router
                guard.check(force=True)
            if profiles[profile]['weights']:
                assert {k:v['image'] for k,v in entry['baseline']['frames'].items()}=={k:v['image'] for k,v in entry['candidate']['frames'].items()}
        assert len(report['profiles'])==(1 if 'transfer_fit' in report else 6)
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()

