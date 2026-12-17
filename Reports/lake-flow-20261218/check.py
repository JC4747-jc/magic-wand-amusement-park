"""python check.py <Unity capture directory> <prior jelly-wave capture directory>"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

base = Path(__file__).resolve().parent
current, prior = map(Path, sys.argv[1:])
data = json.loads((base / 'evidence.json').read_bytes())
before = json.loads((base.parent / 'jelly-wave-20261218/evidence.json').read_bytes())


def load(folder, name, manifest=data):
    path = folder / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['hashes'][name]
    return np.array(Image.open(path).convert('RGBA'), dtype=np.int16)


for angle in ('', 'left-', 'right-'):
    frames = [load(current, f'ripple-{angle}{i}.png') for i in range(4)]
    assert np.abs(frames[0] - frames[-1]).max() <= 1
    for i, frame in enumerate(frames):
        assert np.array_equal(frame[260:353, 415:548], frames[0][260:353, 415:548])
        if i in (1, 2):
            delta = np.abs(frame - frames[0])
            assert delta[490:577, 420:557, :3].mean() > 1
        if not angle:
            old = load(prior, f'ripple-{i}.png', before)
            assert np.array_equal(frame[:, :, 3], old[:, :, 3])
            for x, y, right, bottom in [(483,343,516,408), (528,399,606,448), (348,380,392,408)]:
                assert np.array_equal(frame[y:bottom,x:right], old[y:bottom,x:right])
            assert np.abs(frame-old)[488:562,465:583,:3].mean() > 1

clip = Image.open(base / 'wave.apng')
assert clip.n_frames == 36
for i in range(36):
    clip.seek(i)
    assert np.array_equal(np.asarray(clip.convert('RGBA')), load(current, f'ripple-clip-{i:02}.png'))
print('PASS: three views, phase wrap, reference regions, alpha and 36 APNG frames.')

