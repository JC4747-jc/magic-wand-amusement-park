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
    parser.add_argument('--seats17',action='store_true')
    parser.add_argument('--wood8',action='store_true')
    parser.add_argument('--table9',action='store_true')
    parser.add_argument('--edge11',action='store_true')
    parser.add_argument('--seats960',action='store_true')
    parser.add_argument('--native-seats',action='store_true')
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
        cv2.setNumThreads(1)
        if args.edge11:
            assert not (args.table9 or args.wood8 or args.seats17 or args.seats960 or args.native_seats)
            archive=ROOT/'Reports/edge-chair-20261219/supplement63.zip'
            assert digest(archive)=='f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152'
            sizes={'room':11}
        elif args.table9:
            assert not (args.wood8 or args.seats17 or args.seats960 or args.native_seats)
            archive=ROOT/'Reports/table-pair-20261219/supplement52.zip'
            assert digest(archive)=='fa754ecd1343b44c70ce3d7d905390a1bc1e1bb9610099d17a158f6c3139f650'
            sizes={'room':9}
        elif args.wood8:
            assert not (args.seats17 or args.seats960 or args.native_seats)
            archive=ROOT/'Reports/wood-20261219/supplement43.zip'
            assert digest(archive)=='36f8c1e1b178448c0fea08b4025cd332d722ea4026e566f8dda82fc54703ffc7'
            sizes={'room':8}
        elif args.seats17:
            archive=ROOT/'Reports/lounge-20261219/seats17.zip'
            assert digest(archive)=='988d7c3b9edabb501e17de10f98c8cf66b67c308bcfe421d766dbdf2fec39634'
            sizes={'room':17}
        else:
            archive=ROOT/'Reports/sofa-detail-20261219/detail18-labels.zip'
            assert digest(archive)=='3d1746e6eafdfbab398fc607a0476f8c2d54c85f5fea9463b1818e1f15e4ee4c'
            sizes={'tree':7,'statue':3,'room':8}
        from materialize_six_candidates import verify
        from hashlib import sha256
        with ZipFile(archive) as z:
            doc=json.loads(z.read('index.json'))
            if args.edge11:
                assert len(doc['records'])==63
                doc['records']=[r for r in doc['records'] if r['local'].startswith('edge-chair-20261219/')]
                assert all(r['profile']=='room' and r['gt'] for r in doc['records'])
            if args.table9:
                assert len(doc['records'])==52
                doc['records']=[r for r in doc['records'] if r['local'].startswith('table-pair-20261219/')]
                assert sorted(r['key'] for r in doc['records'] if not r['gt'])==['oi-238450f5d97b2d2b','oi-96cf8b51e360e98e']
            if args.wood8:
                assert len(doc['records'])==43
                doc['records']=[r for r in doc['records'] if r['local'].startswith('wood-20261219/')]
                assert [r['key'] for r in doc['records'] if not r['gt']]==['oi-d7d3cd41bacca7b5']
            assert len(doc['records'])==sum(sizes.values()) and not doc['independent_test'] and not doc['training_approved']
            for r in doc['records']:
                label=z.read(r['member'])
                assert sha256(label).hexdigest()==r['label']
                verify(label,r)
        if args.native_seats:
            assert args.seats960 and args.seats17
            native=ROOT/'Reports/lounge-20261219/native960.json'
            report['native']=digest(native)
            assert report['native']=='6c1e2490e7844641b302b8fd1c3b3ec4fff4a0fefc632937bab7035a8881ef8a'
            original={r['key']:r for r in doc['records']}
            doc=json.loads(native.read_bytes())
            assert len(doc['records'])==4 and not doc['training_approved'] and not doc['independent_test']
            for row in doc['records']:
                old=original[row['key']]
                assert old['image']==row['original'] and old['profile']==row['profile']=='room'
                a,b=old['size']
                w,h=row['size']
                assert w==960 and abs(h-b*w/a)<=1
                assert row['gt']==[[n,[round(x*w/a),round(y*h/b),round(X*w/a),round(Y*h/b)]]
                                   for n,(x,y,X,Y) in old['gt']]
            sizes={'room':4}
        models=[
            ('tree','tree-win-716-fit-20261219','83ba1296c7d9f78deb463634f8d17c07cce164cf1e83c5a9c623eb5a32aeae24'),
            ('statue','statue-win-pose-20261218','ecf65a2cc7b72431dc492b31a07ec1c3ec810ce76f694da4e176db0c0448bc32'),
            ('room','configured','f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'),
            ('room','room-win-716-fit-20261219','33c9729905b9771d843a8667deeb843e015c18e0019f2de933e9801a0b4c535b'),
            ('room','room-win-indoor-fit-20261219-1','f3f66bb091874ed7d34b7af7a8369ed9d9dd218833fe06d25bf465c4fe4517e1'),
            ('room','room-win-dining-fit-20261219-1','304af27eb17d64bb0f0d911fd6795d98e42aa5a45af4903e0895a7546659f120')]
        cfg=server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
        assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
        if args.seats960:
            from dataclasses import replace
            assert args.seats17
            cfg=replace(cfg,imgsz=960)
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
            if args.seats17 or args.wood8 or args.table9 or args.edge11:assert settings['max_det']==8
            total={n:dict(tp=0,fp=0,fn=0) for n in names}
            for r in doc['records']:
                if r['profile']!=profile:continue
                guard.check()
                p=workspace.parent.parent/r['local']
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
                frames[r['key']]=dict(image=r['image'],truth=r['gt'],detections=pred,counts=result)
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
