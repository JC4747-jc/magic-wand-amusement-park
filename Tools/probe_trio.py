"""Replay additional development fits against pinned pre-fit detections."""
from train_six_dev import ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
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
        audit=ROOT/'Reports/trio-20261218/audit.json'
        assert digest(audit)=='b213db31f64f53c28007a96f7c5c51d0b669099fa97d64e8a1fdbe954e6769bd'
        evidence=ROOT/'Reports/occlusion-fit-20261218/comparison.json'
        assert digest(evidence)=='1e795236eea0cddc2180c992b8725554d1b0110ac32d2f13b9aa5eae70ad3e16'
        prior=json.loads(evidence.read_bytes())
        manifest=ROOT/'TrainingData/trio-20261218.json'
        assert digest(manifest)==json.loads(audit.read_bytes())['manifest']
        rows=json.loads(manifest.read_bytes())['records']
        report.update(audit=digest(audit),manifest=digest(manifest),scope='Isolated group diagnostics',torch=torch.__version__,ultralytics=ultralytics.__version__)
        report.update(profiles={},settings=vars(cfg),source=digest(evidence),gpu=torch.cuda.get_device_name(),
            inputs={p.name:digest(p) for p in [prod,Path(__file__).with_name('score_six_boxes.py'),
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        assert digest(prod)=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        assert all(report[k]==prior[k] for k in ('inputs','settings','torch','ultralytics'))
        from scene_protocol import suppress_overlaps
        transfer=ROOT/'Reports/transfer-six-20261218/evidence.json'
        pose=ROOT/'Reports/statue-pose-20261218/comparison.json'
        assert digest(transfer)=='5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4'
        assert digest(pose)=='90612fa2c73680e4054e09cf6e48734266c5c06e24d949c47183b2000eda2a4b'
        report.update(transfer=digest(transfer),pose=digest(pose))
        for profile in ('plant','tree','statue'):
            fit=json.loads(transfer.read_bytes())['comparisons'][profile]['profiles'][profile]
            photos=[r for r in rows if r['profile']==profile]
            names=profiles[profile]['allowed']
            candidate=workspace.parent/(profile+'-win-transfer-20261218')/'best.pt'
            assert digest(candidate)==fit['candidate']['sha256']
            dev = run/(profile+'.json')
            dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(candidate),validation='DEV_ONLY')}))
            entry = report['profiles'][profile] = {}
            modes=[('candidate',dev)]
            if profile=='plant': modes.insert(0,('baseline',prod))
            if profile=='statue':
                weights=workspace.parent/'statue-win-pose-20261218'/'best.pt'
                fit['pose']={'sha256':json.loads(pose.read_bytes())['fit']['best']}
                assert digest(weights)==fit['pose']['sha256']
                config=run/'pose.json'
                config.write_text(json.dumps({profile:dict(profiles[profile],weights=str(weights),validation='DEV_ONLY')}))
                modes.append(('pose',config))
            for mode,path in modes:
                configured = profiles[profile]['weights']
                if mode=='baseline' and configured:
                    assert digest(service/configured)==fit['baseline']['sha256']
                router = server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                frames = {}
                totals = {n:dict(tp=0,fp=0,fn=0) for n in names}
                times = []
                for index,r in enumerate(photos):
                    p=ROOT/r['path']
                    assert digest(p)==r['sha256']
                    im=cv2.imread(str(p))
                    assert list(im.shape[:2][::-1])==r['size']
                    gt=[[b[0],b[1:]] for b in r['boxes']]
                    start = time.perf_counter()
                    response,_ = router.infer(SimpleNamespace(image=im,scene=profile,frame_id=index+1))
                    times.append((time.perf_counter()-start)*1000)
                    if mode=='baseline' and not configured:
                        assert response['status'].startswith('SCENE_NOT_CONFIGURED') and not response['detections']
                        entry[mode] = dict(status=response['status'])
                        break
                    assert response['status']=='OK',response['status']
                    assert response['weights_sha256']==fit[mode]['sha256']
                    predictions = [(d['class'],d['confidence'],d['bbox']) for d in response['detections']]
                    assert all(c>=cfg.conf and math.isfinite(c) for _,c,_ in predictions)
                    assert len(predictions)<=profiles[profile]['max_det']
                    counts = score(names,gt,predictions)
                    for name,values in counts.items():
                        for key,value in values.items():
                            totals[name][key]+=value
                    boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(label,conf,*b)),index=j)
                           for j,(label,conf,b) in enumerate(predictions)]
                    kept=[v['index'] for v in suppress_overlaps(boxes,names)]
                    frames[r['id']]=dict(image=digest(p),detections=predictions,counts=counts,gt=gt,
                        kept=kept,filtered=score(names,gt,[predictions[j] for j in kept]))
                    guard.check()
                else:
                    assert len(frames)==len(photos)
                    assert {n:v['tp']+v['fn'] for n,v in totals.items()}=={n:sum(c==n for f in photos for c,*_ in f['boxes']) for n in names}
                    entry[mode] = dict(status='OK',sha256=response['weights_sha256'],max_det=profiles[profile]['max_det'],
                        first_ms=times[0],median_rest_ms=statistics.median(times[1:]),classes=totals,frames=frames)
                del router
                guard.check(force=True)
            if profiles[profile]['weights']:
                assert {k:v['image'] for k,v in entry['baseline']['frames'].items()}=={k:v['image'] for k,v in entry['candidate']['frames'].items()}
        assert len(report['profiles'])==3
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()

