"""Offline development probes. Never access blind queues."""
from train_six_dev import ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
import sys, gc
from zipfile import ZipFile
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
    assert args.run_id.startswith('six-win-compare-room802-')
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
        cv2.setNumThreads(1)
        from six802 import batches, target, pinned, CLASSES
        from materialize_six_candidates import verify
        archive=ROOT/'Reports/six802-20261219/manifest.json'
        manifest=json.loads(pinned(archive,'7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588'))
        from field_coverage import decode
        doc=dict(records=[],classes=CLASSES)
        for item in manifest['records']:
            if item['side']!='valid' or not item['key'].startswith('room/'):continue
            path=target.parent/item['path']
            assert digest(path)==item['image']
            size=list(cv2.imread(str(path)).shape[1::-1])
            label=pinned(path.parent.parent/'labels'/(path.stem+'.txt'),item['label'])
            gt=[[c,b] for c,*b in decode(label,'room',size)]
            doc['records'].append(dict(profile='room',size=size,local=path,image=item['image'],gt=gt,split='valid',key=item['key']))
        assert len(doc['records'])==25
        extra=ROOT/'Reports/edge-chair-20261219/supplement63.zip'
        report['supplement']=digest(extra)
        assert report['supplement']=='f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152'
        with ZipFile(extra) as z:
            for r in json.loads(z.read('index.json'))['records']:
                if r['profile']=='room':
                    verify(z.read(r['member']),r)
                    doc['records'].append(dict(r,split='supplement',key='room/'+r['key'],local=workspace.parent.parent/r['local']))
        sizes={'room':78}
        assert len({r['image'] for r in doc['records']})==78
        models=[('room', 'configured', 'f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'), ('room', 'room-win-base96-fit-20261219-r1', '0bad6865e10dddbc640d6a0f40b6bc8b225434466d71347bec4155ff12894bec'), ('room', 'room-win-plus104-fit-20261219-r1', '5b89d3e855a0deeb5be467f8c0facaf0072dad472ebbde3c09a78cc12c0f35e4')]
        cfg=server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
        assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
        prod=service/'scene_profiles.json'
        profiles=json.loads(prod.read_bytes())
        inputs=[prod,ROOT/'Tools/score_six_boxes.py',*[service/(k+'.py') for k in
                ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]
        report.update(archive=digest(archive),inputs={p.name:digest(p) for p in inputs},settings=vars(cfg),
                      models={},torch=torch.__version__,ultralytics=ultralytics.__version__)
        for profile,tag,h in models:
            if profile not in sizes:continue
            settings=profiles[profile]
            names=doc['classes'][profile]
            assert settings['allowed']==names
            config=prod
            fit_hash=None
            if tag=='configured':
                best=service/settings['weights']
            else:
                best=workspace.parent/tag/'best.pt'
                f=best.parent/'report.json'
                fit=json.loads(f.read_bytes())
                assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and fit['best']==h and fit['run_id']==tag
                fit_hash=digest(f)
                config=run/(tag+'.json')
                config.write_text(json.dumps({profile:dict(settings,weights=str(best),validation='DEV_ONLY')}))
            assert digest(best)==h
            router=server.SceneRouter(None,run/'inactive.pt',config,server.run_yolo_predict,
                                      server.detections_from_result,cfg,cfg.device)
            frames={}
            assert settings['max_det']=={'room':8,'statue':32}[profile]
            total={n:dict(tp=0,fp=0,fn=0) for n in names}
            for r in doc['records']:
                if r['profile']!=profile:continue
                guard.check()
                p=r['local']
                assert p.resolve()==p and digest(p)==r['image']
                im=cv2.imread(str(p))
                assert list(im.shape[1::-1])==r['size']
                reply,_=router.infer(SimpleNamespace(image=im,scene=profile,frame_id=len(frames)+1))
                assert reply['status']=='OK' and reply['weights_sha256']==h,reply.get('status')
                pred=[[d['class'],d['confidence'],d['bbox']] for d in reply['detections']]
                assert len(pred)<=settings['max_det'] and all(n in names and cfg.conf<=v<=1 and
                       len(b)==4 and all(math.isfinite(x) for x in b) for n,v,b in pred)
                result=score(names,r['gt'],pred)
                for n in names:
                    for k,v in result[n].items():total[n][k]+=v
                frames[r['key']]=dict(split=r['split'],image=r['image'],truth=r['gt'],detections=pred,counts=result)
            assert len(frames)==sizes[profile] and digest(best)==h
            report['models'][tag]=dict(profile=profile,best=h,trainingReport=fit_hash,frames=frames,totals=total,max_det=settings['max_det'])
            del router
            gc.collect()
            torch.cuda.empty_cache()
            guard.check(force=True)
        assert report['inputs']=={p.name:digest(p) for p in inputs}
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()
