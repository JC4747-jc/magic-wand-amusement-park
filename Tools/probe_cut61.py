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
    assert args.run_id.startswith('six-win-compare-cut61-')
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
        selected={r['key']:r for r in manifest['records'][786:]}
        sizes={'room':8,'statue':8}
        doc=dict(records=[],classes=CLASSES)
        for profile,(batch,h) in batches.items():
            source=json.loads(pinned(ROOT/'Reports'/batch/'binding.json',h))
            for r in source['records']:
                if r['status']=='hold':
                    assert r['key'] not in selected
                    continue
                item=selected.pop(r['key'])
                assert item['side']=='train' and item['image']==r['sha256'] and item['label']==r['label']
                path=target.parent/item['path']
                lab=path.parent.parent/'labels'/(path.stem+'.txt')
                row=dict(r,profile=profile,image=item['image'],local=item['path'])
                verify(pinned(lab,item['label']),row)
                doc['records'].append(row)
        assert not selected and len(doc['records'])==16
        from field_coverage import decode
        from dataclasses import replace
        baseline=ROOT/'Reports/six-win-compare-added16-20261219-r1/comparison.json'
        prior=json.loads(pinned(baseline,'65de8101c70d8150d1b77a95a69cf15a8f970f424eefdaf4f5d9c1a640cae567'))
        report['baseline']=digest(baseline)
        for r in doc['records']:r['split']='added'
        for item in manifest['records']:
            p=item['key'].split('/')[0]
            if item['side']!='valid' or p not in sizes:continue
            path=target.parent/item['path']
            assert digest(path)==item['image']
            size=list(cv2.imread(str(path)).shape[1::-1])
            label=pinned(path.parent.parent/'labels'/(path.stem+'.txt'),item['label'])
            gt=[[c,b] for c,*b in decode(label,p,size)]
            doc['records'].append(dict(profile=p,size=size,local=item['path'],image=item['image'],
                gt=gt,split='valid',key=item['key']))
            sizes[p]+=1
        assert sizes=={'room':33,'statue':28}
        models=[
            ('room', 'configured', 'f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'),
            ('room', 'room-win-716-fit-20261219', '33c9729905b9771d843a8667deeb843e015c18e0019f2de933e9801a0b4c535b'),
            ('room', 'room-win-bunks-20261218-1', 'b7f6801a9f2640f5be10e2e4df42f582eb98b3448ecabb81fe75d61d7a17e1b8'),
            ('room', 'room-win-dining-fit-20261219-1', '304af27eb17d64bb0f0d911fd6795d98e42aa5a45af4903e0895a7546659f120'),
            ('room', 'room-win-indoor-fit-20261219-1', 'f3f66bb091874ed7d34b7af7a8369ed9d9dd218833fe06d25bf465c4fe4517e1'),
            ('room', 'room-win-occlusion-20261218-1', 'bccb477bf61c46d4f3f2ee82df3bf546316dee5285a8643dcddbcfa2510ea490'),
            ('room', 'room-win-r2-20261218-1', '2195c32295a09153d8502c250c0f9e26d8754cf43cfe38cfc6224b5baeb47b91'),
            ('room', 'room-win-six-fit-20261218', '6c4602478522022d7f617b6e02519c6cf68e32d2f55b2afdc6aaf4acd636d818'),
            ('room', 'room-win-transfer-20261218', '12ff2f078326713f441e79d355c2afb50c1d071df68f176d3da28428227c5902'),
            ('statue', 'statue-win-mosaic-20261218', '87925f29f968148f87aecf794cda30382137f467fcc23f10e4e94cb792f4fe17'),
            ('statue', 'statue-win-pack-20261218', '15c86fc92424361a262bab3ea11e8a963f516e442ce490bd980b0f81eb739ce2'),
            ('statue', 'statue-win-pose-20261218', 'ecf65a2cc7b72431dc492b31a07ec1c3ec810ce76f694da4e176db0c0448bc32'),
            ('statue', 'statue-win-rider-20261218', '806bb93af41e8201ae9d19d798c4b1c566eac4962deaf21786c52ffbe9c878aa'),
            ('statue', 'statue-win-six-fit-20261218', '31d3b5249e6c949892eea4410e384ed0a12c0062b6214eeeb32ad0f41ea84aa7'),
            ('statue', 'statue-win-transfer-20261218', 'a5e5a027f8927c381f485deab20b34825e94386746b883063a07c80ce2a295b2'),
        ]
        cfg=server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
        assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
        prod=service/'scene_profiles.json'
        profiles=json.loads(prod.read_bytes())
        inputs=[prod,ROOT/'Tools/score_six_boxes.py',*[service/(k+'.py') for k in
                ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]
        report.update(archive=digest(archive),inputs={p.name:digest(p) for p in inputs},settings=vars(cfg),
                      models={},torch=torch.__version__,ultralytics=ultralytics.__version__)
        assert prior['inputs']==report['inputs'] and prior['settings']==vars(cfg)
        report['confidence_floor']=.10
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
            low=server.SceneRouter(None,run/'inactive.pt',config,server.run_yolo_predict,
                                   server.detections_from_result,replace(cfg,conf=.10),cfg.device)
            assert prior['models'][tag]['best']==h
            assert 'confidence' not in settings
            frames={}
            assert settings['max_det']=={'room':8,'statue':32}[profile]
            total={n:dict(tp=0,fp=0,fn=0) for n in names}
            for r in doc['records']:
                if r['profile']!=profile:continue
                guard.check()
                p=target.parent/r['local']
                assert p.resolve()==p and digest(p)==r['image']
                im=cv2.imread(str(p))
                assert list(im.shape[1::-1])==r['size']
                frame=SimpleNamespace(image=im,scene=profile,frame_id=len(frames)+1)
                if r['split']=='added':
                    saved=prior['models'][tag]['frames'][r['key']]
                    assert saved['truth']==r['gt'] and saved['image']==r['image']
                    standard=saved['detections']
                else:
                    direct,_=router.infer(frame)
                    assert direct['status']=='OK' and direct['weights_sha256']==h
                    standard=[[d['class'],d['confidence'],d['bbox']] for d in direct['detections']]
                reply,_=low.infer(frame)
                assert reply['status']=='OK' and reply['weights_sha256']==h,reply.get('status')
                pred=[[d['class'],d['confidence'],d['bbox']] for d in reply['detections']]
                assert len(pred)<=settings['max_det'] and all(n in names and .10<=v<=1 and
                       len(b)==4 and all(math.isfinite(x) for x in b) for n,v,b in pred)
                result=score(names,r['gt'],pred)
                for n in names:
                    for k,v in result[n].items():total[n][k]+=v
                frames[r['key']]=dict(split=r['split'],standard=standard,image=r['image'],truth=r['gt'],detections=pred,counts=result)
            assert len(frames)==sizes[profile] and digest(best)==h
            report['models'][tag]=dict(profile=profile,best=h,trainingReport=fit_hash,frames=frames,totals=total,max_det=settings['max_det'])
            del router,low
            gc.collect()
            torch.cuda.empty_cache()
            guard.check(force=True)
        assert report['inputs']=={p.name:digest(p) for p in inputs}
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()
