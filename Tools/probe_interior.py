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
        queue=ROOT/'TrainingData/negatives-20261218.json'
        assert digest(queue)=='0cc90ffd8e8b3aa6f2680472a25f0c19665dfc94a500a9baef6bc0e26008d21e'
        evidence=ROOT/'Reports/confusers-20261218/comparison.json'
        assert digest(evidence)=='d0f2fbae30293e281023348ebbca505aaeef43c3407da827e8df13e9354983f4'
        prior=json.loads(evidence.read_bytes())
        audit=ROOT/'Reports/negatives-20261218/audit.json'
        assert digest(audit)=='6165ada40e844be603c58d8d643a672d45d34b320b0abc97b6d63720f1726604'
        assert not json.loads(audit.read_bytes())['conflicts']
        rows=[dict(r,key=r['id'],image=r['sha256'],gt=r['boxes']) for r in json.loads(queue.read_bytes())['records']]
        assert len(rows)==15 and all(not r['gt'] for r in rows)
        rows=[dict(row,group='negative') for row in rows if row['profile']=='plant']
        trio=ROOT/'TrainingData/trio-20261218.json'
        assert digest(trio)=='3b05851e875f77bf9d6b63d5e2199ea1fcb79b2665328ebbd8a86c1a51399611'
        rows.extend(dict(r,key=r['id'],image=r['sha256'],gt=[[b[0],b[1:]] for b in r['boxes']],group='positive')
                    for r in json.loads(trio.read_bytes())['records'] if r['profile'] in ('plant',))
        valid=ROOT/'Reports/six-review-20261218/queue.json'
        assert digest(valid)=='596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722'
        for r in json.loads(valid.read_bytes())['queue']:
            if r['split']=='valid' and r['profile'] in ('plant',):
                image=RUNS.parent/'datasets/six-dev-3b291be6fb6e'/r['profile']/'valid/images'/(r['key'].split('/')[1]+'.jpg')
                rows.append(dict(r,path=str(image),group='valid'))
        assert len(rows)==len({r['image'] for r in rows})==24
        report.update(valid=digest(valid),positive=digest(trio),queue=digest(queue),scope='Development comparison, separate groups',torch=torch.__version__,ultralytics=ultralytics.__version__,training={})
        report.update(profiles={},settings=vars(cfg),source=digest(evidence),gpu=torch.cuda.get_device_name(),
            inputs={p.name:digest(p) for p in [prod,Path(__file__).with_name('score_six_boxes.py'),
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        assert digest(prod)=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        assert all(report[k]==prior[k] for k in ('inputs','settings','torch','ultralytics'))
        from scene_protocol import suppress_overlaps
        from check_occlusion_fit import load
        for profile in ('plant',):
            photos=[r for r in rows if r['profile']==profile]
            names=profiles[profile]['allowed']
            entry = report['profiles'][profile] = {}
            fit={}
            for mode in ('confusers','interior','baseline'):
                if mode=='baseline':
                    weights=service/profiles[profile]['weights']
                    fit[mode]={'sha256':digest(weights)}
                    assert fit[mode]['sha256']==report['training']['plant-interior']['source']
                else:
                    trained=load(profile+'-win-'+mode+'-20261218-1','train_'+mode)
                    assert trained['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and trained['experiment']==profile
                    assert trained['dev']==('3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31' if mode=='interior' else '2fd3d45531f5fcd20c28775108df430568ad46b6865eced296c7f856ca9c7960')
                    assert trained['names']==names and trained['options']['epochs']==len(trained['metrics'])==20
                    assert trained['stats']['parameter_changed'] and trained['stats']['optimizer_steps']>0
                    weights=workspace.parent/trained['run_id']/'best.pt'
                    assert trained['best']==digest(weights)
                    report['training'][profile+'-'+mode]={k:v for k,v in trained.items() if k!='samples'}
                    fit[mode]={'sha256':trained['best']}
                    path=run/(profile+'-'+mode+'.json')
                path.write_text(json.dumps({profile:dict(profiles[profile],weights=str(weights),validation='DEV_ONLY')}))
                limit=profiles[profile]['max_det']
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
                    assert digest(p)==r['image']
                    im=cv2.imread(str(p))
                    assert list(im.shape[:2][::-1])==r['size']
                    gt=r['gt']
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
                    assert len(predictions)<=limit
                    counts = score(names,gt,predictions)
                    for name,values in counts.items():
                        for key,value in values.items():
                            totals[name][key]+=value
                    boxes=[dict(zip(('class','confidence','x1','y1','x2','y2'),(label,conf,*b)),index=j)
                           for j,(label,conf,b) in enumerate(predictions)]
                    kept=[v['index'] for v in suppress_overlaps(boxes,names)]
                    frames[r['key']]=dict(group=r['group'],image=digest(p),detections=predictions,counts=counts,gt=gt,
                        kept=kept,filtered=score(names,gt,[predictions[j] for j in kept]))
                    guard.check()
                else:
                    assert len(frames)==len(photos)
                    assert {n:v['tp']+v['fn'] for n,v in totals.items()}=={n:sum(c==n for f in photos for c,*_ in f['gt']) for n in names}
                    entry[mode] = dict(status='OK',sha256=response['weights_sha256'],max_det=limit,
                        first_ms=times[0],median_rest_ms=statistics.median(times[1:]),classes=totals,frames=frames)
                del router
                guard.check(force=True)
            assert entry['baseline']['frames'].keys()==entry['interior']['frames'].keys()==entry['confusers']['frames'].keys()
        assert len(report['profiles'])==1
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()






