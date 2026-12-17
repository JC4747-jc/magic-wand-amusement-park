"""Replay two opt-in development profiles using real server inference."""
from train_six_dev import prepare, ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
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
    assert args.experiment==receipt['experiment']=='six-overlap' and args.epochs==receipt['requested_epochs']==0
    assert args.run_id.startswith('six-win-overlap-')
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
        evidence = ROOT/'Reports/transfer-six-20261218/evidence.json'
        assert digest(evidence)=='5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4'
        prior = json.loads(evidence.read_bytes())
        selected = {}
        folders = {}
        weights = {}
        report.update(evidence=digest(evidence),inputs={p.name:digest(p) for p in
            [prod,*[service/(m+'.py') for m in ('tcp_server','scene_router','scene_protocol','discovery','model_artifact','detector_config')]]})
        for scene in ('bugs','statue'):
            fit = prior['fits'][scene]
            path = workspace.parent/fit['run_id']/'best.pt'
            assert digest(path)==fit['best']
            weights[scene]=fit['best']
            data,names,dev = prepare(scene)
            assert dev['dev_sha256']==fit['dev'] and set(names)==set(profiles[scene]['allowed'])
            folders[scene]=data.parent
            selected[scene]=dict(profiles[scene],weights=str(path),validation='DEV_REPLAY_ONLY',deduplicate_overlaps=True)
        config=run/'profiles.json'
        config.write_text(json.dumps(selected))
        loads=[]
        def loader(path):
            loads.append(digest(path))
            return YOLO(str(path))
        router=server.SceneRouter(None,run/'inactive.pt',config,server.run_yolo_predict,
            server.detections_from_result,cfg,cfg.device,loader=loader)
        serial=0
        def infer(route,scene,image):
            nonlocal serial
            serial+=1
            frame=SimpleNamespace(scene=route,image=image,frame_id=serial)
            response,raw=router.infer(frame)
            assert response['status']=='OK',response['status']
            assert response['weights_sha256']==weights[scene] and len(router.models)==1
            assert 'DEV_REPLAY_ONLY' in response['model_validation']
            assert all(d['target_scene']==scene for d in response['detections'])
            infer.raw=server.detections_from_result(raw)
            guard.check()
            return response['detections']

        report['valid']={}
        samples={}
        pair_inputs={}
        for scene in selected:
            old=prior['comparisons'][scene]['profiles'][scene]['candidate']
            folder=folders[scene]/'valid'
            names=prior['fits'][scene]['names']
            totals={n:dict(tp=0,fp=0,fn=0) for n in names}
            frames={}
            for file in sorted((folder/'images').iterdir()):
                key=file.stem
                assert digest(file)==old['frames'][key]['image']
                image=cv2.imread(str(file))
                h,w=image.shape[:2]
                truth=[]
                for line in (folder/'labels'/(key+'.txt')).read_text().splitlines():
                    k,x,y,bw,bh=map(float,line.split())
                    truth.append((names[int(k)],[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]))
                pred=[(d['class'],d['confidence'],d['bbox']) for d in infer(scene,scene,image)]
                counts=score(names,truth,pred)
                for n in names:
                    for k,v in counts[n].items(): totals[n][k]+=v
                frames[key]=dict(predictions=pred,counts=counts)
                if len(truth)==1:
                    pair_inputs.setdefault(scene,[]).append((key,file,truth[0][0]))
                if key in ('commons-123049918','commons-13999583'):
                    assert len(pred)==1
                    samples[scene]=image
            assert set(frames)==set(old['frames'])
            assert totals==old['post_filter_05']['classes']
            report['valid'][scene]=dict(classes=totals,frames=frames,weight=weights[scene])
        assert loads==list(weights.values())
        # Synthetic tensor pairs from the same development photo, never included in scores.
        report['synthetic_pairs']={}
        for scene in ('statue','bugs'):
            cases=report['synthetic_pairs'][scene]={}
            for key,file,label in pair_inputs[scene]:
                image=cv2.imread(str(file))
                pair=np.concatenate([image,image[:,::-1]],axis=1)
                router.trackers.clear()
                trial=cases[key]=dict(label=label,frames=[])
                ids=[]
                for offset in (0,3,6):
                    shifted=np.roll(pair,offset,axis=1)
                    ds=sorted(infer(scene,scene,shifted),key=lambda d:d['centerX'])
                    ids.append([d['instance_id'] for d in ds])
                    paired=(len(ds)==2 and all(d['class']==label for d in ds)
                            and ds[0]['centerX']<image.shape[1]+offset<ds[1]['centerX'])
                    trial['frames'].append(dict(offset=offset,ids=ids[-1],paired=paired,
                        raw=len(infer.raw),boxes=[d['bbox'] for d in ds]))
                trial['stable']=all(f['paired'] for f in trial['frames']) and len(set(ids[0]))==2 and ids[0]==ids[1]==ids[2]
            assert any(t['stable'] for t in cases.values()),scene
        report['multi_train']={}
        for key in ('commons-7381214','commons-2131824','2ccf2343d8d6b899'):
            file=folders['statue']/'train/images'/(key+'.jpg')
            image=cv2.imread(str(file))
            router.trackers.clear()  # separate static photo sessions
            first=infer('statue','statue',image)
            second=infer('statue','statue',image)
            ids=lambda ds:[d['instance_id'] for d in ds]
            assert ids(first)==ids(second) and len(set(ids(first)))==len(first)
            h,w=image.shape[:2]
            gt=[]
            for line in (file.parent.parent/'labels'/(key+'.txt')).read_text().splitlines():
                k,x,y,bw,bh=map(float,line.split())
                gt.append((prior['fits']['statue']['names'][int(k)],[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]))
            counts=score(selected['statue']['allowed'],gt,[(d['class'],d['confidence'],d['bbox']) for d in first])
            report['multi_train'][key]=dict(raw=infer.raw,counts=counts,image=digest(file),classes=[d['class'] for d in first],
                boxes=[d['bbox'] for d in first],distinct_stable_ids=len(first))
        report['discovery']=[]
        for scene in ('bugs','statue')*2:
            ds=infer('discovery',scene,samples[scene])
            assert len(ds)==1
            report['discovery'].append(dict(scene=scene,label=ds[0]['class'],id=ds[0]['instance_id']))
        assert loads==list(weights.values())*4
        for i in range(2):
            assert report['discovery'][i]['id']==report['discovery'][i+2]['id']
        guard.check(force=True)
        report.update(loads=loads,samples=list(guard.samples),status='OVERLAP_DEVELOPMENT_ONLY')
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()

