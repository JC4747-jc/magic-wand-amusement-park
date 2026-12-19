"""Diagnose room chair misses using only the indoor candidate and its development validation set."""
from train_six_dev import prepare, ROOT, RUNS, TrainingGuard, digest, load_admission, host_memory
import time, sys, statistics
from types import SimpleNamespace
from score_six_boxes import score
import argparse, json, os, socket, math
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dining-fit',action='store_true')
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
        cv2.setNumThreads(1)
        previous=ROOT/'Reports/indoor-fit-20261219/comparison.json'
        assert digest(previous)=='7ec2f40f83bd86d598b8c6cd4d6237211f72739b248e81551f9f054469777daa'
        doc=json.loads(previous.read_bytes())
        room=doc['profiles']['room']
        best=workspace.parent/room['trainingRun']/'best.pt'
        assert digest(best)==room['best']
        base=RUNS.parent/'datasets/six-candidate-dc27bb2691f4'
        folder=base/'room/valid'
        manifest=ROOT/'Reports/six-ready-20261219/manifest.json'
        assert digest(manifest)=='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
        data=json.loads(manifest.read_bytes())
        names=data['classes']['room']
        profiles=service/'scene_profiles.json'
        settings=json.loads(profiles.read_bytes())['room']
        assert settings['allowed']==names and settings['max_det']==8 and 'confidence' not in settings
        temp=run/'room.json'
        temp.write_text(json.dumps(dict(room=dict(settings,weights=str(best),validation='DEV_ONLY'))))
        reference=room['router']['frames']
        paths=sorted((folder/'images').iterdir())
        assert len(paths)==len(reference)==25 and {p.stem for p in paths}==reference.keys()
        for p in paths:
            label=folder/'labels'/(p.stem+'.txt')
            for f in [p,label]:
                assert digest(f)==data['files'][f.relative_to(base).as_posix()]
            assert digest(p)==reference[p.stem]['image']
        inputs={k:digest((ROOT/'Tools' if k=='score_six_boxes.py' else service)/k) for k in room['router']['inputs']}
        assert inputs==room['router']['inputs']
        if args.dining_fit:
            from dining_fit import prepare_dining
            from compare_candidates_716 import replay
            _,classes,binding=prepare_dining('room')
            name='room-win-dining-fit-20261219-1'
            current=workspace.parent/name
            fit=json.loads((current/'report.json').read_bytes())
            candidate=current/'best.pt'
            assert fit['run_id']==name and fit['experiment']=='room-dining'
            assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not fit['accepted_for_deployment']
            assert fit['best']==digest(candidate)==digest(RUNS/name/'train/weights/best.pt')
            assert classes==names and fit['dev']==binding['dev_sha256'] and fit['splits']==binding['profiles']['room']
            assert fit['dataset_helper']==digest(ROOT/'Tools/dining_fit.py') and fit['runner']==digest(ROOT/'Tools/train_six_transfer.py')
            assert len(fit['metrics'])==20 and fit['stats']['batches']==480 and fit['stats']['parameter_changed']
            result=replay('room',folder.parent/'data.yaml',names,candidate,run,guard,reference)
            assert result['inputs']==inputs and result['max_det']==8
            changed=[]
            for k,f in result['frames'].items():
                assert f['image']==reference[k]['image'] and f['truth']==reference[k]['truth']
                if f['counts']!=reference[k]['counts']:changed.append(k)
            report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples),room=result,
                          prior=digest(previous),best=fit['best'],trainingRun=name,manifest=fit['dev'],
                          changed=changed,helper=digest(ROOT/'Tools/compare_candidates_716.py'),
                          torch=torch.__version__,ultralytics=ultralytics.__version__)
            return
        report.update(previous=digest(previous),best=digest(best),manifest=digest(manifest),inputs=inputs,
                      profiles={},torch=torch.__version__,ultralytics=ultralytics.__version__,training_started=False)
        for scale in [640,480,800,960]:
            cfg=server.InferenceConfig('cuda:0',False,scale,.05,.7,1)
            router=server.SceneRouter(None,run/'inactive.pt',temp,server.run_yolo_predict,
                                      server.detections_from_result,cfg,cfg.device)
            frames={}
            for i,p in enumerate(paths):
                guard.check()
                im=cv2.imread(str(p))
                reply,_=router.infer(SimpleNamespace(image=im,scene='room',frame_id=i+1))
                assert reply['status']=='OK' and reply['weights_sha256']==room['best']
                pred=[[d['class'],d['confidence'],d['bbox']] for d in reply['detections']]
                assert len(pred)<=8 and all(n in names and .05<=v<=1 for n,v,_ in pred)
                frames[p.stem]=pred
            table={}
            for threshold in [.05,.1,.2,.3,.399,.5,.6]:
                totals={n:dict(tp=0,fp=0,fn=0) for n in names}
                for k,raw in frames.items():
                    detections=[d for d in raw if d[1]>=threshold]
                    counts=score(names,reference[k]['truth'],detections)
                    if scale==640 and threshold==.399:
                        assert counts==reference[k]['counts'] and detections==reference[k]['detections'],k
                    if k=='commons-20066529':focus=counts
                    for n in names:
                        for metric,value in counts[n].items():totals[n][metric]+=value
                table[str(threshold)]=dict(total=totals,focus=focus)
            report['profiles'][str(scale)]=dict(frames=frames,table=table)
            del router
            guard.check(force=True)
        assert digest(best)==room['best']
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()



