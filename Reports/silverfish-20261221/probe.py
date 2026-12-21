"""Offline silverfish diagnostic, with owned-Job admission; never deployment acceptance."""
import argparse
import ctypes
import gc
import json
import os
from pathlib import Path
import re
import shutil
import socket
import sys
import time

sys.path.insert(0,'Tools')
from windows_statue_training_policy import (
    ENVIRONMENT, RUNS, TrainingGuard, digest, fingerprint, host_memory,
)

ROOT = Path(__file__).resolve().parents[2]
def admission(path, run_id, nonce):
    path = Path(path).resolve()
    assert path.is_relative_to((ROOT/'Reports').resolve())
    ready = {'pid': os.getpid(), 'nonce': nonce, 'runner_sha256': digest(Path(__file__))}
    with path.with_suffix('.worker.json').open('x', encoding='utf-8') as f:
        json.dump(ready, f)
    deadline = time.monotonic()+10
    while True:
        try:
            assert path.stat().st_size <= 16384
            record = json.loads(path.read_text(encoding='utf-8-sig'))
            break
        except (FileNotFoundError, json.JSONDecodeError):
            assert time.monotonic() < deadline, 'Admission not issued'
            time.sleep(.05)
    assert record['run_id'] == run_id and record['nonce'] == nonce
    assert record['pid'] == os.getpid() and record['runner_sha256'] == ready['runner_sha256']
    assert record['mode'] == 'INFERENCE_ONLY' and record['fixed_epochs'] == 0
    assert record['owned_job_attached'] and record['lighter_training_excluded']
    assert 0 <= time.time()-record['created_unix'] < 30
    assert record['initial_free_ram_bytes'] >= 6*1024**3
    assert record['initial_gpu_free_bytes'] >= 4*1024**3
    assert Path(sys.prefix).resolve() == ENVIRONMENT.resolve()
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    kernel.IsProcessInJob.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
    member = ctypes.c_int()
    assert kernel.IsProcessInJob(kernel.GetCurrentProcess(), None, ctypes.byref(member)) and member.value
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--admission', required=True)
    parser.add_argument('--nonce', required=True)
    args = parser.parse_args()
    assert re.fullmatch(r'silverfish-[a-z0-9-]{4,48}', args.run_id)
    admitted = admission(args.admission, args.run_id, args.nonce)
    PLAN = Path(__file__).resolve().with_name('binding.json')
    if args.run_id.endswith('-r2'):
        PLAN = PLAN.with_name('long-binding.json')
        assert digest(PLAN) == '53f971359def59ce8e5eee13797dceb93fd05257b503fa802e930913abacfdc7'
    else:
        assert digest(PLAN) == '43fc2dbb5a8a0aaeb0b1c8c150865cb1a0080c0e9182f18a03b1e2a04bb2777b'
    rows = json.loads(PLAN.read_bytes())['records']
    for r in rows:
        r.update(source_path='.codex-tmp/yolo-training/silverfish-20261221/frames/'+r['key']+'.jpg',
                 image_id=r['key'], split=r['side'], size=[640,480], sha256=r['frame'])
        assert not r['boxes']
    plan = dict(models=[dict(name='isolated',path='.codex-tmp/yolo-training/artifacts/bugs-win-source-20261219-r1/best.pt',
                 sha256='005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe')],
                protected_inputs={str(PLAN):digest(PLAN)}, limitations='Pre-reviewed negative images, no independent validation')
    for model in plan['models']:
        assert digest(ROOT/model['path']) == model['sha256']
    for path, expected in plan['protected_inputs'].items():
        assert digest(ROOT/path) == expected
    run, artifacts = RUNS/args.run_id, ROOT/'.codex-tmp/yolo-training/artifacts'/args.run_id
    assert not run.exists() and not artifacts.exists()
    run.mkdir(); artifacts.mkdir(); os.chdir(run)
    before = fingerprint()
    report = {'status': 'RUNNING', 'plan_sha256': digest(PLAN), 'admission': admitted,
              'training_started': False, 'production_activated': False, 'device_validated': False,
              'independent_project_accuracy': False, 'models': [], 'input_hashes': {},
              'limitations': plan['limitations']}
    shutil.copy2(PLAN, artifacts/'comparison-plan.json')
    shutil.copy2(Path(__file__), artifacts/'runner.py')
    guard = None
    try:
        assert host_memory() >= 6*1024**3
        for key, value in {'YOLO_OFFLINE': 'true', 'YOLO_AUTOINSTALL': 'false',
                           'YOLO_CONFIG_DIR': str(run/'config'), 'TORCH_HOME': str(run/'torch-home'),
                           'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1'}.items():
            os.environ[key] = value

        def no_network(*a, **k):
            raise RuntimeError('Network disabled for diagnostic inference')
        socket.create_connection = socket.socket.connect = socket.socket.connect_ex = no_network
        import numpy as np
        import psutil
        import torch
        import ultralytics
        from PIL import Image
        from ultralytics import YOLO, settings
        from ultralytics.utils import events
        assert torch.__version__ == '2.14.1+cu126' and ultralytics.__version__ == '8.4.212'
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        assert torch.cuda.is_available()
        torch.cuda.set_per_process_memory_fraction(.55, 0)
        torch.cuda.reset_peak_memory_stats()
        for key in ('sync', 'clearml', 'comet', 'dvc', 'mlflow', 'raytune', 'tensorboard', 'wandb'):
            if key in settings:
                settings.update({key: False})
        events.events.enabled = False
        guard = TrainingGuard(run, artifacts, torch, psutil)
        guard.check(force=True)
        assert torch.cuda.mem_get_info()[0] >= 4*1024**3
        started = time.monotonic()
        report['versions'] = {'torch': torch.__version__, 'ultralytics': ultralytics.__version__}
        for spec in plan['models']:
            model = YOLO(str(ROOT/spec['path']), task='detect')
            names = dict(model.names)
            assert names == {0:'Cockroach',1:'Spider'}
            ids=list(names)
            model_report=dict(name=spec['name'],sha256=spec['sha256'],images=[],totals_by_original_split={})
            for row in rows:
                guard.check(force=True)
                assert time.monotonic()-started < 180
                path = ROOT/row['source_path']
                assert digest(path) == row['sha256']
                with Image.open(path) as image:
                    rgb = np.array(image.convert('RGB'))
                assert list(rgb.shape[1::-1]) == row['size']
                result = model.predict(rgb[:, :, ::-1].copy(), imgsz=640, conf=.399,
                                       iou=.7, max_det=8, classes=ids, device=0,
                                       half=False, augment=False, save=False,
                                       stream=False, verbose=False)[0]
                predictions = [{'species':names[int(b.cls[0])], 'xyxy': b.xyxy[0].cpu().tolist(), 'confidence': float(b.conf[0].cpu())}
                               for b in result.boxes]
                model_report['images'].append({'image_id':row['image_id'],'predictions':predictions})
                totals=model_report['totals_by_original_split'].setdefault(row['split'],{'images':0,'triggered':0})
                totals['images']+=1
                totals['triggered']+=int(any(p['confidence']>=.5 for p in predictions))
                report['input_hashes'][row['source_path']] = row['sha256']
                del result
                guard.check(force=True)
            report['models'].append(model_report)
            del model
            gc.collect(); torch.cuda.empty_cache()
        assert fingerprint() == before, 'Protected environment/production profile changed'
        for path, expected in plan['protected_inputs'].items():
            assert digest(ROOT/path) == expected
        report.update(status='DIAGNOSTIC_COMPLETED', protected_inputs_unchanged=True,
                      seconds=round(time.monotonic()-started, 3),
                      allocator_peak_bytes=torch.cuda.max_memory_allocated())
    except Exception as exc:
        report.update(status='FAILED', error=type(exc).__name__+': '+str(exc))
        raise
    finally:
        report['resource_samples'] = list(guard.samples) if guard else []
        (artifacts/'report.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'models': [
        {'name': r['name'], 'counts': r['totals_by_original_split']} for r in report['models']]}))


if __name__ == '__main__':
    main()
