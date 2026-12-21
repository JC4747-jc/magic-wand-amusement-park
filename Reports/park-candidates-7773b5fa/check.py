import hashlib
import json
from pathlib import Path
import tempfile
from candidate import build, HERE, ROOT, SERVER, preflight

def verify():
    pins = json.loads((HERE / 'pins.json').read_bytes())
    baseline = SERVER / 'scene_profiles.json'
    original = baseline.read_bytes()
    rows = {}
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for scene, spec in pins.items():
            dest = root / scene
            row = build(scene, dest)
            cfg = dest / 'profile.json'
            blob = cfg.read_bytes()
            assert list(json.loads(blob)) == [scene]
            assert hashlib.sha256(blob).hexdigest() == row['profile_sha256']
            assert preflight(scene, ['--profiles', str(cfg)])['weights_sha256'] == spec['sha256']
            try:
                build(scene, dest)
            except FileExistsError:
                assert cfg.read_bytes() == blob
            else:
                raise AssertionError('Directory reused')
            fake = root / ('damaged-' + scene + '.pt')
            fake.write_bytes(b'bad')
            meta = fake.with_name(spec['metadata'])
            for data, error in [(b'{}','Unexpected training'), ((ROOT / spec['weights']).with_name(meta.name).read_bytes(),
                                 'MODEL_HASH_MISMATCH' if scene == 'statue' else 'Unexpected candidate')]:
                meta.write_bytes(data)
                try:
                    build(scene, root/'invalid', fake)
                except ValueError as exc:
                    assert error in str(exc), str(exc)
                    assert not (root/'invalid').exists()
                else:
                    raise AssertionError('Damaged input accepted')
            rows[scene] = row
    assert original == baseline.read_bytes()
    return rows

if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
