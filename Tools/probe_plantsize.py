"""Paired input-size replay, no deployment or training."""
from train_six_dev import ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
from dataclasses import replace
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
        evidence=ROOT/'Reports/interior-fit-20261218/comparison.json'
        assert digest(evidence)=='15e7dd494113d7f4f1e8837d83756176b155a6dd680010ee4a8450a124a2fefe'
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
                reference=prior['profiles'][profile][mode]
                assert reference['sha256']==fit[mode]['sha256']
                shapes=[]
                def observe(module,inputs):
                    shapes.append(list(inputs[0].shape))
                def predict(model,image,device,config,classes):
                    assert config==replace(cfg,imgsz=resolution,max_det=8)
                    hook=model.model.register_forward_pre_hook(observe)
                    try:
                        return server.run_yolo_predict(model,image,device,config,classes)
                    finally:
                        hook.remove()
                router=server.SceneRouter(None,run/'inactive.pt',path,predict,
                    server.detections_from_result,cfg,cfg.device)
                memo=entry[mode]=dict(sha256=fit[mode]['sha256'],frames={})
                order=[640,960,960,640,960,640,640,960]
                report['measured_order']=order
                for rep,resolution in enumerate([640,960]+order):
                    router.config=replace(cfg,imgsz=resolution)
                    router.trackers.clear()
                    for index,r in enumerate(photos):
                        key=r['key']
                        p=ROOT/r['path']
                        assert digest(p)==r['image']
                        im=cv2.imread(str(p))
                        assert list(im.shape[:2][::-1])==r['size']
                        base=reference['frames'][key]
                        assert r['image']==base['image'] and r['gt']==base['gt'] and r['group']==base['group']
                        frame=SimpleNamespace(image=im,scene=profile,frame_id=index+1)
                        shapes.clear()
                        torch.cuda.synchronize()
                        start=time.perf_counter()
                        response,_=router.infer(frame)
                        torch.cuda.synchronize()
                        elapsed=(time.perf_counter()-start)*1000
                        assert response['status']=='OK',response['status']
                        assert shapes and shapes[-1][:2]==[1,3] and max(shapes[-1][2:])==resolution,shapes
                        assert response['weights_sha256']==memo['sha256']
                        pred=[[row['class'],row['confidence'],row['bbox']] for row in response['detections']]
                        assert len(pred)<=8 and all(math.isfinite(c) and c>=cfg.conf for _,c,_ in pred)
                        if resolution==640:assert pred==base['detections'],(mode,key)
                        guard.check()
                        if rep<2:continue
                        slot=memo['frames'].setdefault(key,{})
                        rec=slot.setdefault(str(resolution),dict(shape=shapes[-1],detections=pred,ms=[]))
                        assert rec['shape']==shapes[-1] and rec['detections']==pred
                        rec['ms'].append(elapsed)
                assert len(memo['frames'])==24
                del router
                guard.check(force=True)
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')

if __name__=='__main__':main()
