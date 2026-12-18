"""Prepare a reviewed Khnh subset, then fine-tune and evaluate from v6."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
import shutil
import zipfile

import train_lighter_v5 as workflow

ROOT = workflow.DATA_ROOT
BASE_DATA = ROOT / 'detect_merged_v6_assgn2'
OUT = ROOT / 'detect_merged_v8_khnh'
RUN = workflow.RUNS / 'lighter-yolo26n-khnh-v8-50e'
SUBSETS = ('old', 'freeze', 'assgn2', 'khnh')

# IDs printed on the review contact sheets. Accepted frames show the body
# clearly and have usable body boxes. Similar-looking stock shots are limited.
WEB = {
    14, 15, 24, 32, 37, 42, 44, 59, 87, 118, 146, 175, 184, 187, 200,
    201, 205, 220, 234, 248, 264, 268, 269, 272, 276, 295,
    525, 528, 533, 538, 545, 578, 613, 638, 655, 658, 663, 690,
    735, 740, 744, 745, 757, 768, 780, 786, 809, 822, 835, 841, 846,
    847, 859, 875, 898, 904, 935, 940, 945, 956, 957, 987, 997, 1000,
    1018, 1041, 1053, 1058, 1070, 1073, 1085, 1098, 1106, 1125,
    1130, 1159, 1167, 1185, 1208, 1211, 1214, 1220, 1243, 1268,
    1276, 1284, 1312, 1328, 1357, 1362, 1364, 1376, 1398,
    1451, 1460, 1476, 1481, 1493, 1503, 1511, 1516, 1524, 1540,
    1548, 1549, 1555, 1557, 1560, 1598, 1600, 1629, 1630,
    1715, 1742, 1802, 1822, 1884, 1904, 1909, 1913, 1923, 1930,
    1998, 2004, 2008, 2012, 2020, 2093, 2105, 2157, 2178, 2211,
    2216, 2271, 2348, 2351, 2354, 2400, 2427, 2498, 2741, 2756,
    2876, 2885, 2899, 2921, 2937, 2947, 4164, 4171, 4188, 4202,
    4266, 4269, 4273, 4305, 4317, 4323, 4364, 4368, 4385, 4398,
    4412, 4416, 4429, 4440, 4476, 4499, 4532, 4538, 4542, 4556,
    4579, 4596, 4602, 4610, 4623, 4625, 4628, 4684, 4699, 4825,
}
OFFICE = {367, 375, 385, 389, 405, 406, 412, 414, 430, 463, 4059}


def prepare():
    rows = json.loads((ROOT / 'audit_khnh/staging.json').read_text())['images']
    accepted = []
    # Additional near-duplicate check across our hand-picked subset.
    for index in sorted(WEB | OFFICE):
        row = rows[index]
        assert row['stage'] == 'review' and row['boxes'], row['name']
        if any((row['dh'] ^ rows[previous]['dh']).bit_count() <= 8 for previous in accepted):
            continue
        accepted.append(index)
    web = [index for index in accepted if index in WEB]
    random.Random(42).shuffle(web)
    holdout_count = round(len(web) * .15)
    assignments = {
        'test': web[:holdout_count],
        'valid': web[holdout_count:2 * holdout_count],
        'train': web[2 * holdout_count:] + [index for index in accepted if index in OFFICE],
    }
    if OUT.exists():
        raise FileExistsError(OUT)
    for split in assignments:
        for kind in ('images', 'labels'):
            shutil.copytree(BASE_DATA / split / kind, OUT / split / kind)
    manifest = []
    with zipfile.ZipFile(ROOT / 'Khnh_v8_source.zip') as archive:
        for split, indexes in assignments.items():
            for index in indexes:
                row = rows[index]
                name = 'khnh_' + Path(row['name']).name
                (OUT / split / 'images' / name).write_bytes(archive.read(row['name']))
                label = ''.join('0 ' + ' '.join(f'{v:.9f}' for v in box) + '\n' for box in row['boxes'])
                (OUT / split / 'labels' / Path(name).with_suffix('.txt')).write_text(label, encoding='utf-8')
                manifest.append(dict(index=index, original=row['name'], image=name, split=split,
                                     source_group='office' if index in OFFICE else 'web'))
        for name in ('data.yaml', 'README.dataset.txt', 'README.roboflow.txt'):
            (OUT / ('source_khnh_' + name)).write_bytes(archive.read(name))
    config = f'path: {OUT.as_posix()}\ntrain: train/images\nval: valid/images\ntest: test/images\nnc: 1\nnames: [lighter]\n'
    (OUT / 'data.yaml').write_text(config, encoding='utf-8')
    for subset in SUBSETS:
        names = ([m['image'] for m in manifest if m['split'] == 'test'] if subset == 'khnh'
                 else [Path(line).name for line in (BASE_DATA / f'{subset}_test.txt').read_text().splitlines() if line])
        paths = [OUT / 'test/images' / name for name in names]
        assert paths and all(path.is_file() for path in paths), subset
        (OUT / f'{subset}_test.txt').write_text('\n'.join(path.as_posix() for path in paths) + '\n', encoding='utf-8')
        (OUT / f'{subset}_eval.yaml').write_text(config.replace('test: test/images', f'test: {subset}_test.txt'), encoding='utf-8')
    total = {split: len(list((OUT / split / 'images').iterdir())) for split in assignments}
    for split in assignments:
        image_stems = {path.stem for path in (OUT / split / 'images').iterdir()}
        label_stems = {path.stem for path in (OUT / split / 'labels').glob('*.txt')}
        assert image_stems == label_stems, split
    report = dict(new_counts=dict(Counter(m['split'] for m in manifest)), total_counts=total,
                  office_train=sum(m['source_group'] == 'office' for m in manifest),
                  similarity_excluded=len(WEB | OFFICE) - len(accepted), manifest=manifest)
    (OUT / 'preparation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print({key: value for key, value in report.items() if key != 'manifest'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['prepare', 'train', 'evaluate'])
    args = parser.parse_args()
    workflow.OUT = OUT
    workflow.RUN = RUN
    workflow.BASE = workflow.RUNS / 'lighter-yolo26n-assgn2-v6-50e/weights/best.pt'
    workflow.BASE_LABEL, workflow.NEW_LABEL = 'v6', 'v8'
    workflow.EVAL_SUBSETS = SUBSETS
    if args.mode == 'prepare':
        prepare()
    elif args.mode == 'train':
        workflow.train()
    else:
        workflow.evaluate()


if __name__ == '__main__':
    main()
