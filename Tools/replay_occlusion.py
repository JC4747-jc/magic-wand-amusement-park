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
        delta=ROOT/'Reports/review-occlusion-20261218/delta.json'
        evidence=ROOT/'Reports/transfer-six-20261218/evidence.json'
        assert digest(delta)=='0ea4559af62f369185b38510fb5e6086d7161fcb0fc70a99f80002a312f03f12'
        assert digest(evidence)=='5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4'
        prior=json.loads(evidence.read_bytes())['comparisons']
        rows=json.loads(delta.read_bytes())['added']
        queue=ROOT/'Reports/six-review-20261218/queue.json'
        snapshot=ROOT/'Reports/statue-pose-20261218/comparison.json'
        assert digest(queue)=='596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722'
        assert digest(snapshot)=='90612fa2c73680e4054e09cf6e48734266c5c06e24d949c47183b2000eda2a4b'
        rows.extend(r for r in json.loads(queue.read_bytes())['queue'] if r['split']=='valid' and r['profile'] in ('room','pet'))
        assert len(rows)==52
        report.update(delta=digest(delta),queue=digest(queue),snapshot=digest(snapshot),scope='Training replay and separate development validation',torch=torch.__version__,ultralytics=ultralytics.__version__)
        report.update(profiles={},settings=vars(cfg),source=digest(evidence),gpu=torch.cuda.get_device_name(),
            inputs={p.name:digest(p) for p in [prod,Path(__file__).with_name('score_six_boxes.py'),
                *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]})
        assert digest(prod)=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        prior_file=ROOT/'Reports/occlusion-check-20261218/evidence.json'
        assert digest(prior_file)=='b4d2a30ad6852891a0440f2ac929073665b7c62fa7f55738325ad47b07adacce'
        pre=json.loads(prior_file.read_bytes())
        assert all(report[k]==pre[k] for k in ('inputs','settings','torch','ultralytics','delta','queue','source'))
        report.update(prior=digest(prior_file),fits={})
        for profile in ('pet','room'):
            assert report['inputs']==dict(json.loads(snapshot.read_bytes())['inputs'],**{'score_six_boxes.py':prior[profile]['inputs']['score_six_boxes.py']})
            fit=prior[profile]['profiles'][profile]
            photos=[r for r in rows if r['profile']==profile]
            names=profiles[profile]['allowed']
            candidate=workspace.parent/(profile+'-win-occlusion-20261218-1')/'best.pt'
            fit_file=candidate.with_name('report.json')
            trained=json.loads(fit_file.read_bytes())
            assert trained['runner']==digest(ROOT/'Tools/train_occlusion.py') and trained['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
            assert trained['dev']=='1ef457d54680c731b96cc2dd3481f883aa39e5d70e6e0ec3bf1c543d8b9bca35'
            report['fits'][profile]=digest(fit_file)
            fit={'candidate':{'sha256':trained['best']}}
            assert digest(candidate)==fit['candidate']['sha256']
            dev = run/(profile+'.json')
            dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(candidate),validation='DEV_ONLY')}))
            entry = report['profiles'][profile] = {}
            for mode,path in [('candidate',dev)]:
                configured = profiles[profile]['weights']
                if mode=='baseline' and configured:
                    assert digest(service/configured)==fit['baseline']['sha256']
                router = server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,
                    server.detections_from_result,cfg,cfg.device)
                frames = {}
                totals = {n:dict(tp=0,fp=0,fn=0) for n in names}
                times = []
                for index,r in enumerate(photos):
                    if r['split']=='valid':
                        p=RUNS.parent/'datasets/six-dev-7aaffa9e2d80'/profile/'valid/images'/(r['key'].split('/')[1]+'.jpg')
                    else:
                        assert r['split']=='candidate' and r['batch']=='occlusion'
                        p=workspace.parent.parent/'occlusion-20261218'/(r['key'].split('-')[-1]+'.jpg')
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
                    assert len(predictions)<=profiles[profile]['max_det']
                    counts = score(names,gt,predictions)
                    for name,values in counts.items():
                        for key,value in values.items():
                            totals[name][key]+=value
                    frames[r['key']] = dict(split=r['split'],image=digest(p),detections=predictions,counts=counts)
                    guard.check()
                else:
                    assert len(frames)==len(photos)
                    assert {n:v['tp']+v['fn'] for n,v in totals.items()}=={n:sum(c==n for f in photos for c,_ in f['gt']) for n in names}
                    entry[mode] = dict(status='OK',sha256=response['weights_sha256'],max_det=profiles[profile]['max_det'],
                        first_ms=times[0],median_rest_ms=statistics.median(times[1:]),classes=totals,frames=frames)
                del router
                guard.check(force=True)
            if profiles[profile]['weights']:
                assert {k:v['image'] for k,v in pre['profiles'][profile]['baseline']['frames'].items()}=={k:v['image'] for k,v in entry['candidate']['frames'].items()}
        assert len(report['profiles'])==2
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()
