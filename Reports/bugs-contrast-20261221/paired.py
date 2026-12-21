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
    assert re.fullmatch(r'contrast-[a-z0-9-]{4,48}', args.run_id)
    admitted = admission(args.admission, args.run_id, args.nonce)
    sys.path.insert(0,str(ROOT/'Tools'))
    from contrast_eval import evaluate
    PLAN = Path(__file__).resolve().with_name("binding.json")
    plan = dict(protected_inputs={str(PLAN):digest(PLAN)}, limitations='Development replay only')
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
        evaluate(report,artifacts,run,guard)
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

if __name__=='__main__': main()
