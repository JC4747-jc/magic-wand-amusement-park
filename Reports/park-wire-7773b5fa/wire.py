"""Local, opt-in packet witness for the existing PICF service."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

LIMIT = 128 * 1024**2
MAX_FRAME = 2 * 1024**2


# Mirrors ParkController.Allows. One explicit profile per private directory.
LABELS = {
    'tree': ('Tree',), 'bugs': ('Cockroach', 'Spider'),
    'statue': ('Statue', 'BronzeBeast'),
    'room': ('chair', 'couch', 'bed', 'dining table', 'Lamp'),
    'plant': ('PottedPlant',), 'pet': ('Cat', 'Dog'),
}


class Witness:
    def __init__(self, directory, scene):
        if scene not in LABELS:
            raise ValueError('Choose one Park scene')
        self.scene = scene
        self.root = Path(directory)
        self.root.mkdir(mode=0o700, exist_ok=False)
        self.keys = set()
        self.size = 0
        self.start = None
        self.closed = False

    def observe(self, packet):
        frame, stamp, w, h, jpeg, scene = packet
        if self.closed or scene != self.scene:
            return
        now = time.monotonic()
        if self.start is None:
            self.start = now
        key = (frame, stamp)
        if (now - self.start >= 120 or len(self.keys) >= 1200 or
                self.size + len(jpeg) > LIMIT or not 0 < len(jpeg) <= MAX_FRAME or
                (w, h) != (640, 480) or min(key) <= 0 or key in self.keys or
                shutil.disk_usage(self.root).free < 2 * 1024**3):
            self.closed = True
            print('Park JPEG recording stopped at limit or invalid frame.', flush=True)
            return
        name = f'{frame}-{stamp}.jpg'
        with (self.root / name).open('xb') as stream:
            stream.write(jpeg)
        row = dict(frame_id=frame, timestamp=stamp, scene=scene, width=w, height=h,
                   sha256=hashlib.sha256(jpeg).hexdigest())
        with (self.root / 'wire.jsonl').open('a', encoding='ascii') as stream:
            stream.write(json.dumps(row) + '\n')
        self.size += len(jpeg)
        self.keys.add(key)


def preflight(scene, args):
    import argparse
    root = Path(__file__).resolve().parents[2] / 'object-detection-demo'
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from scene_protocol import load_profile
    from model_artifact import verify_artifact

    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('--profiles', type=Path, default=root / 'scene_profiles.json')
    options, rest = parser.parse_known_args(args)
    if any(x.startswith('--') and '--profiles'.startswith(x.split('=')[0]) for x in rest):
        raise ValueError('Use the full --profiles option')
    config = options.profiles.resolve()
    profile = load_profile(scene, config)
    checked, digest = verify_artifact((config.parent / profile['weights']).resolve(), profile)
    allowed = set(checked['allowed'])
    active = sorted(allowed.intersection(LABELS[scene]))
    if not active:
        raise ValueError('No matching Unity labels for ' + scene)
    return dict(scene=scene, configured=active, unavailable=sorted(set(LABELS[scene])-allowed),
                validation=checked['validation'], weights_sha256=digest)


def attach(service, witness):
    original = service.read_pico_frame

    def receive(conn, *, include_scene=False):
        packet = original(conn, include_scene=True)
        try:
            witness.observe(packet)
        except OSError as error:
            witness.closed = True
            print('Park JPEG recording stopped:', error, flush=True)
        return packet if include_scene else packet[:5]

    service.read_pico_frame = receive


if __name__ == '__main__':
    if len(sys.argv) < 4 or sys.argv[1] != '--record-scene' or sys.argv[2] not in LABELS:
        raise SystemExit('Use --record-scene SCENE NEW_PRIVATE_FOLDER followed by tcp_server.py options.')
    scene, folder = sys.argv[2:4]
    del sys.argv[1:4]
    try:
        print(json.dumps(preflight(scene, sys.argv[1:])), flush=True)
    except (KeyError, TypeError, ValueError, OSError) as error:
        raise SystemExit(f'Cannot record {scene}: {error}') from error
    import tcp_server
    attach(tcp_server, Witness(folder, scene))
    tcp_server.main()
