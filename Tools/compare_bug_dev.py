"""Insect development replay and offline duplicate suppression check. No fitting or configuration change."""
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
        cfg = server.InferenceConfig('cuda:0',False,server.DEFAULT_IMGSZ,server.DEFAULT_CONF,server.DEFAULT_IOU,1)
        assert (cfg.imgsz,cfg.conf,cfg.iou)==(640,.399,.7)
        prod = service/'scene_profiles.json'
        profiles = json.loads(prod.read_bytes())
        from scene_protocol import suppress_overlaps
        import zipfile, hashlib
        from collections import Counter
        sources = {p.name:digest(p) for p in [prod,ROOT/'Tools/score_six_boxes.py',
            *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]}
        base=workspace.parent
        model=base/'bugs-win-transfer-20261218/best.pt'
        prior=base/'six-win-compare-transfer-bugs-20261218/report.json'
        expected='f020ff44eccaf9ec7076df5c3b0d61279947f0b858ba3667df1d82a6dfb8c890'
        assert digest(model)==expected and digest(prior)=='9c19ed3b5a2e2d3f6477b1787827ace4ec9e3f0c2b346230101cf10fd3021803'
        old=json.loads(prior.read_bytes())
        prev=old['profiles']['bugs']['candidate']
        names=['Cockroach','Spider']
        assert prev['sha256']==expected and old['settings']==vars(cfg) and profiles['bugs']['allowed']==names
        assert not profiles['bugs'].get('deduplicate_overlaps') and profiles['bugs']['max_det']==8
        evidence=ROOT/'Reports/bugs-lineage-20261218/lineage.json'
        scope=ROOT/'Reports/bugs-scope-20261218/audit.json'
        assert digest(evidence)=='1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec'
        assert digest(scope)=='972d260526b88084c7f70e16553d30932c6892b1973267b3613be469984c1116'
        audit=json.loads(scope.read_bytes())
        records={r['key']:r for r in json.loads(evidence.read_bytes())['records']}
        assert len(records)==len(audit['rows'])==198
        dev=run/'bugs.json'
        dev.write_text(json.dumps({'bugs':dict(profiles['bugs'],weights=str(model),validation='DEV_ONLY')}))
        router=server.SceneRouter(None,run/'inactive.pt',dev,server.run_yolo_predict,server.detections_from_result,cfg,cfg.device)
        report.update(inputs=sources,prior=digest(prior),weights=expected,scope=digest(scope),lineage=digest(evidence),
            config=vars(cfg),profile=profiles['bugs'],gpu=torch.cuda.get_device_name(),torch=torch.__version__,rows=[])
        def frames():
            with zipfile.ZipFile(ROOT/'.codex-tmp/yolo-training/six-dev-650-r2-20261218.zip') as z:
                for r in audit['rows']:
                    path=r['image']
                    key=Path(path).stem
                    rec=records[key]
                    assert rec['split'] in ('train','valid') and path=='bugs/'+rec['split']+'/images/'+key+'.jpg'
                    assert rec['image']==r['imageSHA256'] and rec['label']==r['labelSHA256']
                    yield key,rec['split'],z.read(path),z.read(path.replace('/images/','/labels/').replace('.jpg','.txt')),r
            k=audit['candidate']['key']
            assert k not in records
            yield (k,'unassigned',(ROOT/'.codex-tmp/yolo-training/bugs-inat-field-context-20261123/frames'/(k+'.jpg')).read_bytes(),
                   (scope.parent/(k+'.proposed.txt')).read_bytes(),
                   dict(boxes=audit['boxes'],imageSHA256=audit['candidate']['camera_sha256'],labelSHA256=audit['labelSHA256']))
        def triples(ds):return [[d['class'],d['confidence'],d['bbox']] for d in ds]
        for i,(key,split,raw,label,r) in enumerate(frames()):
            guard.check()
            assert hashlib.sha256(raw).hexdigest()==r['imageSHA256'] and hashlib.sha256(label).hexdigest()==r['labelSHA256']
            im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
            h,w=im.shape[:2]
            gt=[]
            for line in label.decode().splitlines():
                c,x,y,b,d=map(float,line.split())
                gt.append([names[int(c)],[(x-b/2)*w,(y-d/2)*h,(x+b/2)*w,(y+d/2)*h]])
            assert [list(map(round,b)) for c,b in gt]==r['boxes']
            response,_=router.infer(SimpleNamespace(image=im,scene='bugs',frame_id=i+1))
            assert response['status']=='OK' and response['weights_sha256']==expected
            ds=response['detections']
            pred=triples(ds)
            filtered=triples(suppress_overlaps(ds,set(names)))
            if split=='valid':
                assert prev['frames'][key]['image']==r['imageSHA256']
            report['rows'].append(dict(key=key,index=i,split=split,image=r['imageSHA256'],gt=gt,small=r.get('small',False),
                raw=pred,filtered=filtered,counts=score(names,gt,pred),after=score(names,gt,filtered)))
        assert Counter(r['split'] for r in report['rows'])==dict(train=182,valid=16,unassigned=1)
        assert {r['key'] for r in report['rows'] if r['split']=='valid'}==set(prev['frames'])
        guard.check(force=True)
        report.update(status='COMPARED_DEVELOPMENT_ONLY',samples=list(guard.samples))
    finally:
        (workspace/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    main()



