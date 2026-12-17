"""Check field annotations against the pinned Bridge protocol, without running a model."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from prepare_field_labels_20261217 import ROOT, NAMES, audit, digest, require

CASES = {
    'lighter': ['LighterDemon'], 'tree': ['WhompingWillow', 'SeasonTree'],
    'bugs': ['PixelCritter'], 'statue': ['HistoricStatue'], 'room': ['Bedroom'],
    'plant': ['DeskPlant'], 'pet': ['MangaPet']
}


def check(plant_background=False, room_more=False, figures=False, beasts=False, room_test=False, pet_mixed=False, pet_holdout=False):
    index, files = audit(outdoor=True, plant_background=plant_background, room_more=room_more, figures=figures, beasts=beasts, room_test=room_test, pet_mixed=pet_mixed, pet_holdout=pet_holdout)
    ref = index['parent']
    inputs = {}

    def source(path):
        blob = subprocess.check_output(['git', 'show', ref + ':' + path], cwd=ROOT)
        inputs[path] = digest(blob)
        return blob

    demo = ROOT / 'object-detection-demo'
    protocol = source('object-detection-demo/scene_protocol.py')
    require(protocol.replace(b'\r\n', b'\n') == (demo/'scene_protocol.py').read_bytes().replace(b'\r\n', b'\n'),
            'Run against the pinned protocol version')
    sys.path.insert(0, str(demo))
    import scene_protocol as policy
    config = source('object-detection-demo/scene_profiles.json')
    profiles = json.loads(config)
    for path in ['Assets/Scenes/BridgeStereoFusion.unity', 'Assets/Scripts/MagicMR/ParkActor.cs',
                 'object-detection-demo/tcp_server.py']:
        source(path)
    require(set(profiles) == set(CASES) == set(index['counts']) == set(policy.SCENES)-{'discovery'}, 'routes')
    result = {}
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'profiles.json'
        path.write_bytes(config)
        for key, p in profiles.items():
            names = NAMES[key]
            require(policy.native_class_filter(names, p) is None, key)
            canonical = [p['aliases'].get(n.lower(), n) for n in names]
            require(canonical == p['allowed'], key)
            try:
                status = policy.load_profile(key, path)['validation']
            except ValueError as exc:
                require(p['weights'] is None and str(exc).startswith('SCENE_NOT_CONFIGURED:'), key)
                status = str(exc)
            if p['weights']:
                source('object-detection-demo/' + p['weights'])
            splits = index['counts'][key]
            for split, counts in splits.items():
                require(set(counts['boxes']) == set(names), (key, split))
            result[key] = dict(cases=CASES[key], label_order=names, allowed=canonical,
                               profile_status=status, weights=p['weights'], splits=splits,
                               missing_background=[k for k,v in splits.items() if not v['backgrounds']])
            if room_more or figures or beasts or room_test or pet_mixed or pet_holdout:
                support = {}
                for split, counts in splits.items():
                    rows = [r for r in index['records'] if r['profile'] == key and r['split'] == split]
                    support[split] = {}
                    for name in names:
                        positive = [r for r in rows if name in r['classes']]
                        groups = {r['source_group'] for r in positive}
                        boxes = sum(r['classes'].count(name) for r in positive)
                        require(0 < len(groups) <= len(positive) <= boxes == counts['boxes'][name],
                                (key, split, name))
                        support[split][name] = dict(images=len(positive), source_groups=len(groups), boxes=boxes)
                result[key]['class_support'] = support
    return dict(source=ref, hashes=inputs, profiles=result, model_inference=False,
                index_sha256=digest((json.dumps(index, indent=2, ensure_ascii=False)+'\n').encode()))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--plant-background', action='store_true')
    parser.add_argument('--room-more', action='store_true')
    parser.add_argument('--figures', action='store_true')
    parser.add_argument('--beasts', action='store_true')
    parser.add_argument('--room-test', action='store_true')
    parser.add_argument('--pet-mixed', action='store_true')
    parser.add_argument('--pet-holdout', action='store_true')
    args = parser.parse_args()
    print(json.dumps(check(args.plant_background, args.room_more, args.figures, args.beasts, args.room_test, args.pet_mixed, args.pet_holdout), indent=2, sort_keys=True))

