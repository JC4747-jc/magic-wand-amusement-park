"""Offline Tree baseline diagnostic, with owned-Job admission; never deployment acceptance."""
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

from windows_statue_training_policy import (
    ENVIRONMENT, RUNS, TrainingGuard, digest, fingerprint, host_memory,
)

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'Reports/tree-context-20261221/plan.json'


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
    assert re.fullmatch(r'tree-baseline-[a-z0-9-]{4,48}', args.run_id)
    global PLAN
    mining = args.run_id.startswith('tree-baseline-negatives-')
    if mining:
        PLAN = ROOT / 'Reports/tree-negatives-20261221/plan.json'
    admitted = admission(args.admission, args.run_id, args.nonce)
    plan = json.loads(PLAN.read_text(encoding='utf-8'))
    assert plan['mode'] == 'INFERENCE_ONLY' and not plan['deployment_approved']
    rows = plan['diagnostic_images']
    assert (len(rows),len(plan['models'])) == ((245,2) if mining else (88,5))
    if mining:
        from runpy import run_path
        assert plan == run_path(str(PLAN.with_name('prepare.py')))['build']()
    for row in rows:
        assert digest(ROOT/row['source_path']) == row['sha256']
        assert row['role'] == ('training_context' if mining else 'previously_observed_diagnostic')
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
            ids = [i for i, name in names.items() if name == 'Tree']
            assert len(ids) == 1, 'Require exact checkpoint Tree class; no guessed aliases'
            model_report = {'name': spec['name'], 'sha256': spec['sha256'], 'class_count': len(names),
                            'tree_class_id': ids[0], 'relevant_names': {str(i): n for i, n in names.items()
                                if n in ('Tree', 'Spider', 'Sculpture', 'Bronze sculpture', 'Cockroach')},
                            'images': [], 'totals_by_original_split': {}}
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
                predictions = [{'xyxy': b.xyxy[0].cpu().tolist(), 'confidence': float(b.conf[0].cpu())}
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
