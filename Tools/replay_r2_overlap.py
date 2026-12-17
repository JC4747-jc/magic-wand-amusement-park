"""Collect unfiltered SceneRouter outputs for offline overlap comparisons."""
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
        from assemble_six_r2 import DST,ZipFile,lab,CLASSES
        assert digest(DST)=='50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be'
        pins={
    "room-win-occlusion": "7a90a0b21269fb76a43d3c34359f92849e674ef335408ed653fdd56767bbeadb",
    "room-win-r2": "f231a3d9ad83828464ba10d2b3ea8b9179940d280d011b6e7464cd3f6340e70f",
    "tree-win-confusers": "b811e78ddac7c7eb3707e2613a2e6ea5937d7a44c566683aad78253b86202dac",
    "tree-win-r2": "21f18d2915607f540ab9f2c899005e1e0f36d556460aee69c611021e7deef933",
    "plant-win-interior": "e32c7b2655a7f0089ac6df3f8639b26637eb53316c5a59c59658a20f9579bc70",
    "plant-win-confusers": "f2c70d86d21f494a8710487f020e46ae083cd4edf764ba59676d3eba1aead1bb"
}
        report.update(archive=digest(DST),fits=pins,torch=torch.__version__,ultralytics=ultralytics.__version__)
        report.update(profiles={},settings=vars(cfg),gpu=torch.cuda.get_device_name(),
            inputs={p.name:digest(p) for p in [prod,Path(__file__).with_name('score_six_boxes.py'),
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        for profile,experiments in [('room',['public','occlusion','r2']),('tree',['confusers','r2']),('plant',['public','confusers','interior'])]:
            names=CLASSES[profile]
            photos=[]
            stress={'608fda8c976e0ac5','commons-25977877','occlusion-8059435'} if profile=='room' else set()
            with ZipFile(DST) as z:
                for k in sorted(k for k in z.namelist() if k.startswith(profile+'/valid/images/') or (k.startswith(profile+'/train/images/') and Path(k).stem in stress)):
                    p=run/Path(k).name
                    with p.open('xb') as f:f.write(z.read(k))
                    h,w=cv2.imread(str(p)).shape[:2]
                    gt=[]
                    for line in z.read(lab(k)).splitlines():
                        c,x,y,a,b=map(float,line.split())
                        gt.append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
                    photos.append(dict(path=p,key=k,split=k.split('/')[1],image=digest(p),size=[w,h],gt=gt))
            assert len(photos)-len(stress)==dict(room=25,tree=8,plant=11)[profile]
            entry=report['profiles'][profile]={}
            for mode in experiments:
                key=profile+'-win-'+mode
                if mode=='public':
                    candidate=service/profiles[profile]['weights']
                    trained={'best':'f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'}
                    assert digest(candidate)==trained['best']
                else:
                    folder=workspace.parent/(key+'-20261218-1')
                    assert digest(folder/'report.json')==pins[key]
                    trained=json.loads((folder/'report.json').read_bytes())
                    assert trained['names']==names and trained['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
                    candidate=folder/'best.pt'
                    assert digest(candidate)==trained['best']
                dev=run/(key+'.json')
                dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(candidate),validation='DEV_ONLY')}))
                router = server.SceneRouter(None,run/'inactive.pt',dev,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                frames = {}
                totals = {n:dict(tp=0,fp=0,fn=0) for n in names}
                times = []
                for index,r in enumerate(photos):
                    p=r['path']
                    assert digest(p)==r['image']
                    im=cv2.imread(str(p))
                    assert list(im.shape[:2][::-1])==r['size']
                    gt=r['gt']
                    start = time.perf_counter()
                    response,_ = router.infer(SimpleNamespace(image=im,scene=profile,frame_id=index+1))
                    times.append((time.perf_counter()-start)*1000)
                    assert response['status']=='OK',response['status']
                    assert response['weights_sha256']==trained['best']
                    predictions = [(d['class'],d['confidence'],d['bbox']) for d in response['detections']]
                    assert all(c>=cfg.conf and math.isfinite(c) for _,c,_ in predictions)
                    assert len(predictions)<=profiles[profile]['max_det']
                    counts = score(names,gt,predictions)
                    for name,values in (counts.items() if r['split']=='valid' else []):
                        for key,value in values.items():
                            totals[name][key]+=value
                    frames[r['key']] = dict(split=r['split'],image=digest(p),detections=predictions,counts=counts)
                    guard.check()
                else:
                    assert len(frames)==len(photos)
                    assert {n:v['tp']+v['fn'] for n,v in totals.items()}=={n:sum(c==n for f in photos if f['split']=='valid' for c,_ in f['gt']) for n in names}
                    entry[mode] = dict(status='OK',sha256=response['weights_sha256'],max_det=profiles[profile]['max_det'],
                        first_ms=times[0],median_rest_ms=statistics.median(times[1:]),classes=totals,frames=frames)
                del router
                guard.check(force=True)
        assert len(report['profiles'])==3
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()


