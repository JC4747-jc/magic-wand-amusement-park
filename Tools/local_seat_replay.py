"""Bounded seat and indoor development replays. No fitting or production changes."""
from train_six_dev import ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
import sys
from types import SimpleNamespace
from score_six_boxes import score
import argparse, json, os, socket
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
    assert args.run_id.startswith('six-win-compare-seat-')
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
        from scene_protocol import suppress_overlaps
        import zipfile, hashlib
        from collections import Counter
        sources = {p.name:digest(p) for p in [prod,ROOT/'Tools/score_six_boxes.py',
            *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]}
        base=workspace.parent
        if args.run_id.startswith('six-win-compare-seat-extended-'):
            from indoor_comparison import validate
            report.update(inputs=sources,settings=vars(cfg),helper=digest(ROOT/'Tools/indoor_comparison.py'),
                          torch=torch.__version__,ultralytics=ultralytics.__version__)
            validate(report,base,run,guard)
            guard.check(force=True)
            report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
            return
        if args.run_id.startswith('six-win-compare-seat-indoor-'):
            from indoor_router import evaluate
            report.update(inputs=sources,settings=vars(cfg),helper=digest(ROOT/'Tools/indoor_router.py'),
                          torch=torch.__version__,ultralytics=ultralytics.__version__)
            evaluate(report,server,profiles,prod,base,run,cfg,guard)
            guard.check(force=True)
            report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
            return
        import gc,math
        from urllib.parse import urlsplit
        from urllib.request import url2pathname
        from review_seat import build,PAGE,OUT,canonical
        data,page,groups=build()
        assert PAGE.read_bytes()==page and digest(PAGE)=='290acd60a3669bbe31f0eaeb19d70e04f6f9ce350922f0657e132dbe0c46e20f'
        assert canonical(groups)==(OUT/'groups.json').read_bytes()
        assert digest(OUT/'groups.json')=='5c6f8fc895ab087fe63eb4f2387f699fdfb3da597dce7e7926ce62eae90ec09b'
        rows=data['rows'][713:]
        assert len(rows)==8 and all(r['change']=='seat' and r['split']=='held' and r['role']=='linked' for r in rows)
        pins={'room':'60ed909d121e1a11fdf7fe805b39b7d6996047950b2f71da5919e88499f69744',
              'plant':'ae0097963bd66114fa78db22ceaabf5ea1e4977fca08a9bd1ca147113aab3011',
              'tree':'63f73c84bf420d863451a613ba51f5202c535d63c0f5d15b32b32f42326d684a'}
        assert sources['scene_profiles.json']=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        report.update(inputs=sources,settings=vars(cfg),groups=digest(OUT/'groups.json'),page=digest(PAGE),
            gpu=torch.cuda.get_device_name(),torch=torch.__version__,profiles={},previous=pins)
        del pins['tree']
        for profile,pin in pins.items():
            prior=base/('six-win-compare-transfer-'+profile+'-20261218')/'report.json'
            assert digest(prior)==pin
            previous=json.loads(prior.read_bytes())['profiles'][profile]
            model=base/(profile+'-win-transfer-20261218')/'best.pt'
            assert digest(model)==previous['candidate']['sha256']
            dev=run/(profile+'.json')
            dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(model),validation='DEV_ONLY')}))
            entry=report['profiles'][profile]={}
            for mode,path in [('baseline',prod),('candidate',dev)]:
                guard.check(force=True)
                configured=mode=='candidate' or profiles[profile]['weights']
                if configured and mode=='baseline':
                    assert digest(service/configured)==previous[mode]['sha256']
                router=server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,server.detections_from_result,cfg,cfg.device)
                frames=entry[mode]=[]
                for i,r in enumerate(rows):
                    if r['profile']!=profile:continue
                    guard.check()
                    raw=Path(url2pathname(urlsplit(r['url']).path)).read_bytes()
                    assert hashlib.sha256(raw).hexdigest()==r['image']
                    im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
                    assert list(im.shape[:2][::-1])==r['size']
                    response,result=router.infer(SimpleNamespace(image=im,scene=profile,frame_id=i+1))
                    f=dict(key=r['key'],image=r['image'],label=r['label'],group=r['group'],gt=r['gt'],status=response['status'])
                    frames.append(f)
                    if not configured:
                        assert profile=='tree' and response['status'].startswith('SCENE_NOT_CONFIGURED') and not response['detections']
                        continue
                    assert response['status']=='OK',response['status']
                    assert response['weights_sha256']==previous[mode]['sha256']
                    names=profiles[profile]['allowed']
                    pred=[[d['class'],d['confidence'],d['bbox']] for d in response['detections']]
                    assert len(pred)<=8 and all(c in names and cfg.conf<=s<=1 and all(map(math.isfinite,b)) for c,s,b in pred)
                    f.update(weights=response['weights_sha256'],pred=pred,counts=score(names,r['gt'],pred))
                del router,result
                gc.collect()
                torch.cuda.empty_cache()
        guard.check(force=True)
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()



