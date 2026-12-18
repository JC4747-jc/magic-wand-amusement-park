"""Paired offline pet development evaluation. No fitting or configuration change."""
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
        from ultralytics import settings
        import cv2
        from ultralytics.utils import events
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
        import gc, zipfile, hashlib
        root = Path('D:/MagicMRSourceCandidate/pet-totalrecon-source-20261123')
        archive = ROOT/'.codex-tmp/yolo-training/six-dev-652-20261218.zip'
        audit = ROOT/'Reports/pet-scope-20261218/audit.json'
        assert digest(audit)=='ffd48d1ecc0ac127af52214889634a2c5c455088231ddd18408b8dad9dd6a2ca'
        data = json.loads(audit.read_bytes())
        assert digest(archive)==data['archive']
        names = ['Cat','Dog']
        candidate = root/'yolo11s.pt'
        baseline = service/'yolov8n.pt'
        assert digest(candidate)=='85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5'
        assert digest(baseline)=='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'
        dev = run/'pet.json'
        dev.write_text(json.dumps({'pet':dict(profiles['pet'],weights=str(candidate),validation='DEV_ONLY')}))
        report.update(archive=data['archive'],audit=digest(audit),profile=profiles['pet'],gpu=torch.cuda.get_device_name(),
            config=vars(cfg),sources={p.name:digest(p) for p in [prod, ROOT/'Tools/score_six_boxes.py',
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        sha = lambda b: hashlib.sha256(b).hexdigest()
        with zipfile.ZipFile(archive) as z:
            keys = sorted(k for k in z.namelist() if k.startswith('pet/') and '/images/' in k)
            assert len(keys)==len(data['records'])==120
            def frames():
                for i,k in enumerate(keys):
                    r = data['records'][i]
                    raw = z.read(k)
                    label = z.read(k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
                    assert sha(raw)==r['image'] and sha(label)==r['label'] and r['index']==i
                    w,h = r['size']
                    gt = []
                    for line in label.decode().splitlines():
                        c,x,y,b,d = map(float,line.split())
                        gt.append((names[int(c)],[(x-b/2)*w,(y-d/2)*h,(x+b/2)*w,(y+d/2)*h]))
                    yield raw,r['split'],gt,(h,w)
                for folder,start,kind in [('rectified-f425',180,'Cat'),('rectified-dog-f425',147,'Dog')]:
                    for j in range(start,start+3):
                        yield (root/folder/f'{j:05d}/left.png').read_bytes(),kind+str(j),None,None
            for mode,path,weight in [('baseline',prod,baseline),('candidate',dev,candidate)]:
                router = server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                rows = []
                warm = []
                expected = digest(weight)
                for i,(raw,split,gt,size) in enumerate(frames()):
                    im = cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
                    assert size is None or im.shape[:2]==size
                    for j in range(4 if i==0 else 1):
                        guard.check()
                        torch.cuda.synchronize()
                        start = time.perf_counter()
                        response,_ = router.infer(SimpleNamespace(image=im,scene='pet',frame_id=i+j+1 if not i else i+4))
                        torch.cuda.synchronize()
                        ms = (time.perf_counter()-start)*1000
                        assert response['status']=='OK' and response['weights_sha256']==expected,response['status']
                        if not i and j<3: warm.append(ms)
                    pred = [(d['class'],d['confidence'],d['bbox']) for d in response['detections']]
                    rows.append(dict(image=sha(raw),split=split,ms=ms,pred=pred,gt=gt,
                        counts=score(names,gt,pred) if gt is not None else None))
                times = sorted(r['ms'] for r in rows[:120])
                totals = {}
                for key in ('train','valid','empty','mixed'):
                    group = [r for r in rows[:120] if r['split']==key or (key=='empty' and not r['gt'])
                             or (key=='mixed' and len({c for c,b in r['gt']})==2)]
                    totals[key] = dict(n=len(group),hits=sum(bool(r['pred']) for r in group),
                        classes={c:{m:sum(r['counts'][c][m] for r in group) for m in ('tp','fp','fn')} for c in names})
                report[mode] = dict(weights=expected,warm=warm,median=statistics.median(times),
                    p95=times[math.ceil(.95*len(times))-1],totals=totals,rows=rows)
                del router
                gc.collect()
                torch.cuda.empty_cache()
                guard.check(force=True)
        assert [r['image'] for r in report['baseline']['rows']]==[r['image'] for r in report['candidate']['rows']]
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()


