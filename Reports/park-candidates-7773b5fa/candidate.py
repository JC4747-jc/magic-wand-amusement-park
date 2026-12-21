"""Build a new, single-scene PC test profile. Never start inference or change defaults."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / 'object-detection-demo'
sys.path[:0] = [str(SERVER), str(HERE.parent / 'park-wire-7773b5fa')]
from discovery import DiscoveryPool
from scene_protocol import load_profile, native_class_filter
from wire import preflight

def build(scene, folder, weights=None):
    spec = json.loads((HERE / 'pins.json').read_bytes())[scene]
    path = (ROOT / (weights or spec['weights'])).resolve(strict=True)
    meta = path.with_name(spec['metadata'])
    raw = meta.read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec['metadata_sha256']:
        raise ValueError('Unexpected training report or metadata')
    report = json.loads(raw)
    names = dict(enumerate(report['names'] if 'names' in report else report['classes']))
    profile = dict(spec['profile'], weights=path.as_posix(), validation='DEV_REPLAY_ONLY_PICO_PENDING')
    doc = json.dumps({scene:profile}, indent=2).encode('ascii')
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / 'profile.json'
        cfg.write_bytes(doc)
        result = preflight(scene, ['--profiles', str(cfg)])
        if result['weights_sha256'] != spec['sha256']:
            raise ValueError('Unexpected candidate weights')
        direct = load_profile(scene, cfg)
        selected = native_class_filter(names, direct)
        source, = DiscoveryPool(cfg, cfg.parent).sources
        routes = DiscoveryPool.profile(source, names)['routes']
        labels = [direct['aliases'].get(names[i].lower(), names[i]) for i in
                  (names if selected is None else selected)]
        if (source['sha256'] != spec['sha256'] or sorted(labels) != result['configured']
                or routes != dict.fromkeys(labels, scene)):
            raise ValueError('Direct and discovery routes disagree')
    result.update(routes=routes, imgsz=spec['imgsz'], profile_sha256=hashlib.sha256(doc).hexdigest())
    if folder is not None:
        folder.mkdir(exist_ok=False)
        with (folder / 'profile.json').open('xb') as stream:
            stream.write(doc)
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('scene', choices=['tree','bugs','statue'])
    parser.add_argument('--new-folder', type=Path)
    parser.add_argument('--weights', type=Path, help='Same exact file with its original adjacent metadata')
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.scene, args.new_folder, args.weights), indent=2))
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(f'Candidate unavailable: {exc}') from exc
