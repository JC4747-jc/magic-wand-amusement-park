"""Four sequential scene candidates. Training-side diagnostic only."""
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
    parser.add_argument('--limit-audit',action='store_true')
    parser.add_argument('--dense-audit',action='store_true')
    parser.add_argument('--plant-targets',action='store_true')
    args = parser.parse_args()
    if args.plant_targets and not args.dense_audit:parser.error('Plant targets require dense audit')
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
        from scene_protocol import suppress_overlaps
        import zipfile, hashlib
        import gc
        sources = {p.name:digest(p) for p in [prod,ROOT/'Tools/score_six_boxes.py',
            *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]}
        base=workspace.parent
        weights={
          "plant-win-interior-20261218-1": "c63b5896562d99de51a53a5a486a7c6c6de84f09ee70e05e3e0260a9b074750f",
          "tree-win-r2-20261218-1": "e5bd1fb249efc881e5788f8d7e4d46e629956de0eb2a03988d19f81d882c5432",
          "statue-win-pose-20261218": "ecf65a2cc7b72431dc492b31a07ec1c3ec810ce76f694da4e176db0c0448bc32",
          "room-win-bunks-20261218-1": "b7f6801a9f2640f5be10e2e4df42f582eb98b3448ecabb81fe75d61d7a17e1b8"
}
        coverage=ROOT/'Reports/six-review-674-20261218/coverage.json'
        assert digest(coverage)=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
        index=json.loads(coverage.read_bytes())
        report.update(inputs=sources,coverage=digest(coverage),gpu=torch.cuda.get_device_name(),
                    torch=torch.__version__,config=vars(cfg),scenes={})
        if args.limit_audit:
            prior=ROOT/'Reports/six-win-compare-trainaudit-20261218-2/comparison.json'
            report['baseline']=digest(prior)
            assert report['baseline']=='a3d48c470a3d123db39201d7d2fe0f16118705cd37ea4011bd56c729276a994e'
            old=json.loads(prior.read_bytes())
            assert all(old[k]==report[k] for k in ('inputs','coverage','config','torch','gpu','policy'))
        for run_id,expected in weights.items():
            scene=run_id.split('-')[0]
            if args.dense_audit and scene!=('plant' if args.plant_targets else 'room'):continue
            if args.limit_audit:
                if scene not in ('plant','room'):continue
                previous=old['scenes'][scene]
                assert profiles[scene]==previous['profile'] and profiles[scene]['max_det']==8
                assert previous['weight']==expected
                profiles[scene]=dict(profiles[scene],max_det=16)
            model=base/run_id/'best.pt'
            fit=model.with_name('report.json')
            trained=json.loads(fit.read_bytes())
            names=trained['names']
            assert trained['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
            assert digest(model)==trained['best']==expected and names==profiles[scene]['allowed']
            dev=run/(scene+'.json')
            if args.dense_audit:
                assert not args.limit_audit and profiles[scene]['max_det']==8
                manifest=ROOT/f'Reports/{scene}-dense-20261218/labels.json'
                report['labels']=digest(manifest)
                assert report['labels']=={'room':'08d14999ad45c2a90b49e38a30be80dd8734e36ced37a5c58541570ff9da747f',
                    'plant':'03096b819237da583733aea5ece81e9969b0d46af502652bc63e6295dd8232a1'}[scene]
                batch=json.loads(manifest.read_bytes())
                assert batch['names']==names and batch['coverage']==digest(coverage)
                report['scope']=batch['status']
                for limit in (8,16):
                    profile=dict(profiles[scene],max_det=limit,weights=str(model),validation='DEV_ONLY')
                    dev.write_text(json.dumps({scene:profile}))
                    router=server.SceneRouter(None,run/'inactive.pt',dev,server.run_yolo_predict,server.detections_from_result,cfg,cfg.device)
                    rows=[]
                    report['scenes'][str(limit)]=dict(weight=expected,fit=digest(fit),profile=profile,rows=rows)
                    for i,r in enumerate(batch['records']):
                        guard.check()
                        raw=(ROOT/r['path']).read_bytes()
                        assert hashlib.sha256(raw).hexdigest()==r['sha256']
                        im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
                        gt=[[names[0 if j or args.plant_targets else 3],box] for j,box in enumerate(r['boxes_xyxy'])]
                        response,_=router.infer(SimpleNamespace(image=im,scene=scene,frame_id=i+1))
                        assert response['status']=='OK' and response['weights_sha256']==expected
                        ds=response['detections']
                        pred=[[p['class'],p['confidence'],p['bbox']] for p in ds]
                        filtered=[[p['class'],p['confidence'],p['bbox']] for p in suppress_overlaps(ds,set(names))]
                        row=dict(id=r['id'],image=r['sha256'],gt=gt,pred=pred,filtered=filtered)
                        if not args.plant_targets:
                            row.update(counts=score(names,gt,pred),post=score(names,gt,filtered))
                        rows.append(row)
                    del router
                    gc.collect()
                    torch.cuda.empty_cache()
                    guard.check(force=True)
                continue
            dev.write_text(json.dumps({scene:dict(profiles[scene],weights=str(model),validation='DEV_ONLY')}))
            router=server.SceneRouter(None,run/'inactive.pt',dev,server.run_yolo_predict,server.detections_from_result,cfg,cfg.device)
            rows=[]
            archive=workspace.parent.parent/('room-dev-bunks-20261218.zip' if scene=='room' else 'six-dev-650-r2-20261218.zip')
            archive_sha=digest(archive)
            assert archive_sha==index['inputs'][archive.relative_to(ROOT).as_posix()]
            report['scenes'][scene]=dict(run=run_id,weight=expected,fit=digest(fit),archive=archive_sha,
                profile=profiles[scene],rows=rows)
            with zipfile.ZipFile(archive) as z:
                members=[k for k in z.namelist() if k.startswith(scene+'/train/images/')]
                images={Path(k).stem:k for k in members}
                assert len(images)==len(members)
                for i,r in enumerate(index['rows']):
                    key=r['key']
                    if r['role'] not in ('train','added') or not key.startswith(scene+'/'):continue
                    guard.check()
                    stem=key.split('/')[1]
                    raw=z.read(images[stem])
                    lab=z.read(scene+'/train/labels/'+stem+'.txt')
                    assert hashlib.sha256(raw).hexdigest()==r['image'] and hashlib.sha256(lab).hexdigest()==r['label']
                    im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
                    h,w=im.shape[:2]
                    gt=[]
                    for line in lab.decode().splitlines():
                        c,x,y,b,d=map(float,line.split())
                        assert c in range(len(names)) and b>0 and d>0
                        gt.append([names[int(c)],[(x-b/2)*w,(y-d/2)*h,(x+b/2)*w,(y+d/2)*h]])
                    assert len(gt)==r['boxes']
                    response,_=router.infer(SimpleNamespace(image=im,scene=scene,frame_id=i+1))
                    assert response['status']=='OK' and response['weights_sha256']==expected
                    ds=response['detections']
                    def triples(seq):return [[p['class'],p['confidence'],p['bbox']] for p in seq]
                    pred=triples(ds)
                    after=triples(suppress_overlaps(ds,set(names)))
                    rows.append(dict(index=i,key=key,role=r['role'],image=r['image'],size=[w,h],gt=gt,pred=pred,
                        filtered=after,counts=score(names,gt,pred),post=score(names,gt,after)))
            assert len(rows)==trained['splits']['train']['images']
            del router
            gc.collect()
            torch.cuda.empty_cache()
            guard.check(force=True)
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()




