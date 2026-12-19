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
    assert args.experiment==receipt['experiment']=='compare716-bugs' and args.epochs==receipt['requested_epochs']==0
    assert args.run_id.startswith('six-win-val-insect-')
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
        sources = {p.name:digest(p) for p in [prod,ROOT/'Tools/score_six_boxes.py',
            *[service/(m+'.py') for m in ('tcp_server','detector_config','scene_protocol','scene_router','discovery','model_artifact')]]}
        from check_roach_groups import verify,out
        from dataclasses import replace
        import gc
        cv2.setNumThreads(1)
        binding=verify(local=True)
        assert binding=="79e4d3e38193f5c4c57ce9b64190f7168e38b35291dddd7741c4c233a2427598"
        meta=json.loads((out/"binding.json").read_bytes())
        items=[x for x in meta["records"] if x["status"]=="pending-review"]
        ref=ROOT/"Reports/six-win-val-sourcebugs-20261219-r1/report.json"
        assert digest(ref)=="975405c7a9afc6edec67e2eee21101fb7ed8c61c6f7124fa3fbdcb51c7b1edb0"
        previous=json.loads(ref.read_bytes())["comparison"]["runs"]
        profile=profiles["bugs"]
        assert profile["allowed"]==meta["classes"] and profile["max_det"]==8
        assert not profile.get("deduplicate_overlaps") and "confidence" not in profile
        modes={"raw":cfg, "probe":replace(cfg,conf=.05), "up960":replace(cfg,imgsz=960),
               "original640":cfg, "original960":replace(cfg,imgsz=960)}
        report.update(inputs=sources,binding=binding,reference=digest(ref),
                      effective={k:vars(replace(c,max_det=8)) for k,c in modes.items()},
                      profile=profile,torch=torch.__version__,ultralytics=ultralytics.__version__,
                      training_started=False,independent_review_verified=False,models={})
        for tag,entry in previous.items():
            assert sources==entry["router"]["inputs"]
            model=workspace.parent/entry["trainingRun"]/"best.pt"
            assert digest(model)==entry["best"] and digest(model.with_name("report.json"))==entry["trainingReport"]
            local=run/(tag+".json")
            local.write_text(json.dumps({"bugs":dict(profile,weights=str(model),validation="DEV_ONLY")}))
            rows={x["key"]:dict(frame=x["frame"],truth=x["gt"]) for x in items}
            report["models"][tag]=dict(weights=entry["best"],rows=rows)
            for mode,config in modes.items():
                calls=[]
                def observed(model,image,device,actual,classes):
                    assert vars(actual)==report["effective"][mode]
                    calls.append(list(image.shape))
                    return server.run_yolo_predict(model,image,device,actual,classes)
                router=server.SceneRouter(None,run/"inactive.pt",local,observed,
                                           server.detections_from_result,config,config.device)
                for index,item in enumerate(items):
                    key=item["key"]
                    native=mode.startswith("original")
                    path=workspace.parent.parent/out.name/("" if native else "frames")/(key+".jpg")
                    assert digest(path)==item["sha256" if native else "frame"]
                    im=cv2.imread(str(path))
                    assert list(im.shape)==([*reversed(item["size"]),3] if native else [480,640,3])
                    if native and "crop" in item:
                        x0,y0,x1,y1=item["crop"]
                        im=np.ascontiguousarray(im[y0:y1,x0:x1])
                        rows[key]["sourceCrop"]=item["crop"]
                    result,_=router.infer(SimpleNamespace(image=im,scene="bugs",frame_id=index+1))
                    assert result["status"]=="OK" and result["weights_sha256"]==entry["best"]
                    detections=result["detections"]
                    assert len(detections)<=8
                    def triples(ds):
                        return [[d["class"],d["confidence"],d["bbox"]] for d in ds]
                    assert len(calls)==index+1 and calls[-1]==list(im.shape)
                    boxes=triples(detections)
                    if native:
                        rows[key].setdefault("native",{})[mode]=boxes
                        l,t,r,b=item["content"]
                        sx,sy=(r-l)/im.shape[1],(b-t)/im.shape[0]
                        boxes=[[n,c,[l+x*sx,t+y*sy,l+X*sx,t+Y*sy]] for n,c,(x,y,X,Y) in boxes]
                    rows[key][mode]=boxes
                    if mode=="raw":
                        rows[key]["filtered"]=triples(suppress_overlaps(detections,set(meta["classes"])))
                    guard.check()
                del router, _
                gc.collect()
                guard.check(force=True)
            for row in rows.values():
                row["counts"]={mode:score(meta["classes"],row["truth"],row[mode])
                               for mode in [*modes,"filtered"]}
        assert digest(prod)==sources[prod.name] and verify(local=True)==binding
        report.update(status="VALIDATED_DEVELOPMENT_ONLY",samples=list(guard.samples))
    finally:
        (workspace/"report.json").write_text(json.dumps(report,indent=2),encoding="utf8")


if __name__=="__main__":
    main()




