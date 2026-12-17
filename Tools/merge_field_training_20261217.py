"""Build a local review ZIP. Preserve field splits and never export legacy holdouts."""
import argparse
import json
import re
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from PIL import Image
from prepare_field_labels_20261217 import NAMES, digest, dhash, require

BASE = Path('.codex-tmp/yolo-training')
FIELD = BASE / 'field-pet-holdout-20261217.zip'
PROFILES = ('bugs', 'tree', 'statue')
PARENT = 'e055d33418561f1721692303c9a833ea04c0d6c8'
PINS = {
    "TrainingData/bugs-context-20261217.json": "4085def5f26c736590116ce588fb7f6be2b141e215157d97e9d5ea95613bce95",
    "TrainingData/bugs-house-context-20261123.json": "91a0703d97acf44606e28fff0867428181f687e066899c366d63eefdb677db3b",
    "TrainingData/statue-profile-split-v4.json": "2ff3bee8f183db168cd5477f2f43282893a56c8f125fd9997a2f1e5ae548f6da",
    "TrainingData/tree-profile-split-v1.json": "7e423a705ea6711274bb1142f6b395da61a49833d80dd50fed94e63ff3ef1ade",
    "TrainingData/bugs-pet-training-negative-candidates-20261122.json": "4753b153d5b72eda46b9f45a1aebb6e4b3f6ee07969be8ea18f3b653d94ef011",
    "TrainingData/bugs-red-edge-negative-candidates-20261122.json": "7a5d194f616650ef4c7afc34467a67d8e39ba7837f6f85b3f3d2eef519347a37",
    "TrainingData/bugs-field-scale-candidates-20261122.json": "351fab727a2ac9aa11499cf27372bd51ab3bade96b361ae0565a03408db1a44f",
    "TrainingData/bugs-inat-training-context-20261123.json": "50e40d59ac3a38786f46c8e2ebb017d5ec3b54d042288e4e5faddb3301f4c2b8",
    "TrainingData/bugs-inat-field-context-20261123-v2.json": "47e2c63c98c3d3383d6cc3700ebc95ece55d9f9f34f0c0f5d879f97a5f93d858",
    ".codex-tmp/yolo-training/bugs-inat-field-context-20261123/merged-records-v2.json": "2c0aac831602b4b48acb62b8b13c189f867d6be8150cc48f29d563f2f0c80a66"
}


def checked(path, pin):
    raw = Path(path).read_bytes()
    require(digest(raw) == pin, path)
    return raw


def materialize():
    records, retained, files, origins, pixels, hashes = [], [], {}, {}, {}, {}
    inputs = {}
    for name, pin in PINS.items():
        inputs[name] = json.loads(checked(name, pin))

    rects = {r['key']: r['content_rect'] for r in inputs['TrainingData/bugs-context-20261217.json']['records']}

    def add(profile, key, split, groups, image, label, classes, cohort, expected=None):
        require(split in ('train', 'valid', 'test') and groups and all(groups), key)
        require(re.fullmatch(r'[\w.-]+', key), key)
        for group in groups:
            require(origins.setdefault((profile, group), split) == split, (key, group, split))
        with Image.open(BytesIO(image)) as im:
            ext = {'PNG': 'png', 'JPEG': 'jpg'}[im.format]
            w, h = im.size
            px = digest(im.convert('RGB').tobytes())
            require(px not in pixels, (key, pixels.get(px)))
            pixels[px] = key
            full = dhash(im)
            if profile == 'bugs' and cohort == 'field':
                x, y, width, height = rects[key]
                im = im.crop((x, y, x+width, y+height))
            hashes[profile, key, split, cohort] = full, dhash(im)
        lines = label.decode('ascii').splitlines()
        require(len(lines) == len(classes) == len(set(lines)), key)
        for i, line in enumerate(lines):
            idx, *values = line.split()
            require(idx == str(NAMES[profile].index(classes[i])), (key, line))
            x, y, bw, bh = map(float, values)
            coords = (x-bw/2, y-bh/2, x+bw/2, y+bh/2)
            require(bw > 0 and bh > 0 and all(-1e-6 <= v <= 1.000001 for v in coords), key)
            if expected is not None:
                require(all(abs(u-v) < 1e-6 for u, v in zip(coords, expected[i], strict=True)), (key, coords, expected[i]))
        row = dict(profile=profile, id=key, split=split, groups=sorted(set(groups)),
                   classes=classes, cohort=cohort, image_sha256=digest(image), label_sha256=digest(label))
        if cohort == 'legacy' and split != 'train':
            retained.append(row)
            return
        root = f'{profile}/{split}'
        row.update(image=f'{root}/images/{key}.{ext}', label=f'{root}/labels/{key}.txt')
        require(row['label'] not in files, key)
        files[row['image']] = image
        files[row['label']] = label
        records.append(row)

    require(digest(FIELD.read_bytes()) == 'b52ae17ea32cbef7a907840ef677a8449b34654f290bc3f417eb52fd1af33ea4', FIELD)
    with ZipFile(FIELD) as z:
        raw = z.read('index.json')
        require(digest(raw) == 'cd3f504d9c2cc6c3a29acde542a41b3a32febf2a403ddf3be199283df8bfaa08', FIELD)
        for r in json.loads(raw)['records']:
            p, key, split = r['profile'], r['id'], r['split']
            if p not in PROFILES:
                continue
            root = f'{p}/{split}'
            img, txt = z.read(f'{root}/images/{key}.jpg'), z.read(f'{root}/labels/{key}.txt')
            require((digest(img), digest(txt)) == (r['image_sha256'], r['label_sha256']), key)
            add(p, key, split, [r['source_group']], img, txt, r['classes'], 'field')

    for p, version in [('tree', 'v1'), ('statue', 'v4')]:
        data = inputs[f'TrainingData/{p}-profile-split-{version}.json']
        require(data['names'] == NAMES[p], p)
        for r in data['records']:
            key = r['image_id']
            img = checked(r['source_path'], r['sha256'])
            require(list(Image.open(BytesIO(img)).size) == r['size'], key)
            groups = [r['component_id']]
            author = r['provenance'].get('author')
            if author:
                groups.append('author-name:' + author.casefold().strip())
            lines = []
            for box in r['boxes']:
                a, b, c, d = box['xyxy_normalized']
                lines.append(f"{box['class_id']} {(a+c)/2:.9f} {(b+d)/2:.9f} {c-a:.9f} {d-b:.9f}\n")
            add(p, key, r['split'], groups, img, ''.join(lines).encode(),
                [x['class'] for x in r['boxes']], 'legacy', [x['xyxy_normalized'] for x in r['boxes']])

    bugs = inputs['TrainingData/bugs-house-context-20261123.json']
    folder = Path(bugs['data_yaml']).parent
    require(json.loads(checked(bugs['data_yaml'], bugs['data_yaml_sha256']))['names'] == NAMES['bugs'], 'bugs')
    groups = {}
    for path, data in inputs.items():
        if path.startswith('TrainingData/bugs-'):
            for r in data.get('rows', data.get('records', [])):
                key = r.get('key') or 'red-edge-' + r['id']
                groups[key] = [r.get('source_group') or r.get('author_group')]
    prior = {r['key']: r for r in inputs[(BASE / 'bugs-inat-field-context-20261123/merged-records-v2.json').as_posix()]}
    for r in bugs['existing_pairs'] + bugs['records']:
        key = r['key']
        if key in prior:
            old = prior[key]
            require(old['split'] == r['split'] and old['sha256'] == r['sha256']['image'], key)
            ih, lh = old['sha256'], r['sha256']['label']
            source = old.get('provenance_groups') or groups[key]
            classes = [x['class'] for x in old['boxes']]
            boxes = [x['xyxy_normalized'] for x in old['boxes']]
        else:
            ih, lh = r['sha256'], r['label_sha256']
            source, classes = [r['source_group']], [r['class_name']]
            w, h = Image.open(folder / r['paths']['image']).size
            if r['box'] is None:
                require(r['class_name'] in ('Other', 'moving-robot') and lh == digest(b''), key)
                boxes, classes = [], []
            else:
                boxes = [[v/n for v, n in zip(r['box'], (w,h,w,h), strict=True)]]
        add('bugs', key, r['split'], source, checked(folder / r['paths']['image'], ih),
            checked(folder / r['paths']['label'], lh), classes, 'legacy', boxes)

    near, padded = [], []
    for (p, k, split, cohort), a in hashes.items():
        if cohort != 'legacy':
            continue
        for (q, j, other, batch), b in hashes.items():
            if p == q and batch == 'field':
                full, content = [(x ^ y).bit_count() for x,y in zip(a,b)]
                if full <= 6:
                    padded.append([k,j,full,content])
                if content <= 6:
                    near.append([k,j,content])
    # Pinned pixels manually compared: horizontal cockroach vs vertical silverfish.
    require(near == [['inat-402366316', 'inat-photo-710617067', 6]], near)
    counts = {}
    for p in PROFILES:
        files[p+'/data.yaml'] = ('train: train/images\nval: valid/images\ntest: test/images\nnames: '
                                + json.dumps(NAMES[p]) + '\n').encode()
        counts[p] = {}
        for split in ('train','valid','test'):
            rows = [r for r in records if r['profile'] == p and r['split'] == split]
            counts[p][split] = dict(images=len(rows), legacy=sum(r['cohort']=='legacy' for r in rows),
                                    backgrounds=sum(not r['classes'] for r in rows),
                                    boxes=Counter(c for r in rows for c in r['classes']))
    require(len(retained) == 39 and len(records) == 328, (len(retained),len(records)))
    index = dict(parent=PARENT, pins=PINS, field_zip=digest(FIELD.read_bytes()), counts=counts,
                 legacy_not_exported=retained, records=records, training_approved=False,
                 nearest_review_pairs=near, full_frame_candidates=padded, accepted_for_deployment=False)
    files['index.json'] = (json.dumps(index, indent=2, sort_keys=True)+'\n').encode()
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    files = materialize()
    with ZipFile(args.out, 'x') as z:
        for name in sorted(files):
            z.writestr(ZipInfo(name), files[name])
    with ZipFile(args.out) as z:
        require(z.namelist() == sorted(files) and all(z.read(n) == files[n] for n in files), 'readback')
    print(len(files), digest(files['index.json']), digest(args.out.read_bytes()))


if __name__ == '__main__':
    main()

