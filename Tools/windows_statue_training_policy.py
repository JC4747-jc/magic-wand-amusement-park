"""Windows admission/resource policy for the fixed non-lighter experiment; no ML imports."""
from collections import deque
import ctypes
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENT = Path('D:/MagicMRTraining/yolo-cuda-20261118/venv')
RUNS = Path('D:/MagicMRTraining/yolo-cuda-20261118/runs')


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(256*1024), b''):
            value.update(block)
    return value.hexdigest()


def directory_bytes(folder):
    total = count = 0
    for path in Path(folder).rglob('*'):
        if path.is_symlink():
            raise RuntimeError('Unexpected training output symlink')
        if path.is_file():
            count += 1
            if count > 1000:
                raise RuntimeError('Training output exceeds 1000 files')
            total += path.stat().st_size
    return total


def host_memory():
    class MemoryStatus(ctypes.Structure):
        _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in
            ('totalPhysical', 'availablePhysical', 'totalPage', 'availablePage', 'totalVirtual', 'availableVirtual', 'availableExtended')]
    result = MemoryStatus()
    result.length = ctypes.sizeof(result)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(result)):
        raise RuntimeError('Cannot establish Windows host memory')
    return result.availablePhysical


def validate_admission(record, run_id, nonce, pid, now, source_hash, environment):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{3,60}', run_id) or not re.fullmatch(r'[a-f0-9]{32}', nonce):
        raise ValueError('Invalid run ID or admission nonce')
    expected = dict(run_id=run_id, nonce=nonce, pid=pid, runner_sha256=source_hash,
                    fixed_epochs=20, owned_job_attached=True, lighter_training_excluded=True)
    for key, value in expected.items():
        if record.get(key) != value or type(record.get(key)) is not type(value):
            raise ValueError('Windows admission mismatch: '+key)
    if not 0 <= now-record['created_unix'] <= 30:
        raise ValueError('Stale/future Windows training admission')
    if str(environment).replace('\\', '/').rstrip('/').casefold() != str(ENVIRONMENT).replace('\\', '/').rstrip('/').casefold():
        raise ValueError('Use the verified isolated CUDA environment')
    if record.get('initial_free_ram_bytes', 0) < 6*1024**3 or record.get('initial_gpu_free_bytes', 0) < 4*1024**3:
        raise ValueError('Initial host/GPU memory gate not established')


def load_admission(path, run_id, nonce, pid, source_hash):
    path = Path(path).resolve()
    if not path.is_relative_to((ROOT/'Reports').resolve()):
        raise ValueError('Admission must be a small explicit Reports receipt')
    # Windows venv python.exe can be a redirector with a different PID from the
    # interpreter. Announce the actual worker before any ML imports; the launcher
    # must verify this process belongs to its exact Job before issuing admission.
    ready = path.with_suffix('.worker.json')
    with ready.open('x', encoding='utf-8') as stream:
        json.dump(dict(pid=pid, nonce=nonce, runner_sha256=source_hash), stream)
    deadline = time.monotonic()+10
    while True:
        try:
            if path.stat().st_size > 16*1024:
                raise ValueError('Oversized Windows admission receipt')
            record = json.loads(path.read_text('utf-8-sig'))
            break
        except (FileNotFoundError, json.JSONDecodeError):
            if time.monotonic() > deadline:
                raise RuntimeError('Launcher admission receipt was not established')
            time.sleep(.05)
    validate_admission(record, run_id, nonce, pid, time.time(), source_hash, sys.prefix)
    handle = ctypes.windll.kernel32.GetCurrentProcess
    handle.restype = ctypes.c_void_p
    current = handle()
    contained = ctypes.c_int()
    method = ctypes.windll.kernel32.IsProcessInJob
    method.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
    if not method(current, None, ctypes.byref(contained)) or not contained.value:
        raise ValueError('Worker is not contained in a Windows Job')
    return record


def enforce_sample(sample):
    if sample['host_free_bytes'] < 3*1024**3:
        raise RuntimeError('Host RAM below 3 GiB')
    if sample['process_rss_bytes'] > 3*1024**3:
        raise RuntimeError('Worker RSS above 3 GiB')
    if sample['gpu_free_bytes'] < 1024**3:
        raise RuntimeError('Global GPU free memory below 1 GiB')
    if sample['run_bytes'] > 128*1024**2 or sample['artifact_bytes'] > 64*1024**2:
        raise RuntimeError('Run/artifact byte budget')
    if sample['elapsed_s'] > 900:
        raise RuntimeError('Candidate experiment 900 second deadline')


def fingerprint():
    paths = [ROOT/'.venv/Lib/site-packages/torch/version.py',
             ROOT/'.venv/Lib/site-packages/ultralytics/__init__.py',
             ROOT/'object-detection-demo/scene_profiles.json',
             ENVIRONMENT/'Lib/site-packages/torch/version.py',
             ENVIRONMENT/'Lib/site-packages/torchvision/version.py']
    return {str(path): digest(path) for path in paths}


class TrainingGuard:
    def __init__(self, folder, artifacts, torch, psutil):
        self.folder, self.artifacts, self.torch = folder, artifacts, torch
        self.process = psutil.Process()
        self.started = time.monotonic()
        self.last = 0
        self.samples = deque(maxlen=256)

    def check(self, *args, force=False):
        now = time.monotonic()
        if not force and now-self.last < 5:
            return
        self.last = now
        free, _ = self.torch.cuda.mem_get_info()
        sample = dict(elapsed_s=round(now-self.started, 3), host_free_bytes=host_memory(),
                      process_rss_bytes=self.process.memory_info().rss,
                      gpu_free_bytes=free, run_bytes=directory_bytes(self.folder),
                      artifact_bytes=directory_bytes(self.artifacts),
                      torch_allocated_bytes=self.torch.cuda.memory_allocated(),
                      torch_reserved_bytes=self.torch.cuda.memory_reserved())
        self.samples.append(sample)
        enforce_sample(sample)
        for drive, minimum in [('C:/', 20*1024**3), ('D:/', 25*1024**3)]:
            if shutil.disk_usage(drive).free < minimum:
                raise RuntimeError('Disk floor crossed: '+drive)
