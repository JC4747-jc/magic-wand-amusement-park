"""Assemble seven separate YOLO datasets locally, without combining class IDs."""
from collections import Counter
from io import BytesIO
import argparse
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, ZipInfo

from PIL import Image
from merge_field_training_20261217 import BASE, FIELD, NAMES, checked, dhash, digest, require

PARENT = 'c3e16c6aa41db771ab7015c97694e043d0df75bb'
LEGACY = BASE / 'field-legacy-20261217.zip'
PINS = {
    'TrainingData/room-furniture-coco-development-split-20261122.json': 'acc1d8a5f6fa9bc2c48e139d6b31e4dae2941ca2f177a39131526c60cc449c97',
    'TrainingData/pet-training-preset-v2.json': '856055f81f8e4ea9ab8d5b65d0e2f789af3eba7f71b08fe27cae4e4a0cb0a25b',
    'Reports/pet-v2-background-20261121/frozen-v2.json': '2b9c4b29cfc2edaf4a983339a5c73085c82c8bc9ebf4d354fbf0405338041dee',
}
FIELD_SHA = 'b52ae17ea32cbef7a907840ef677a8449b34654f290bc3f417eb52fd1af33ea4'
LEGACY_SHA = 'b254634f9f42b19bc32be39cfe4662a35c8b004a97af9a804c4ed9d26a36a83f'


def build():
    room, preset, pet = [json.loads(checked(k,v)) for k,v in PINS.items()]
    require(preset['manifest_sha256'] == PINS[Path(preset['manifest']).as_posix()], 'pet preset')
    require(room['names'] == NAMES['room'] and pet['names'] == preset['names'] == NAMES['pet'], 'classes')
    checked(FIELD, FIELD_SHA)
    checked(LEGACY, LEGACY_SHA)
    files, rows, exclude, pixels, groups, visual = {}, [], [], {}, {}, []

    def track(key, split, img, aliases, legacy):
        for alias in aliases:
            require(alias and groups.setdefault(alias, split) == split, (key, alias))
        im = Image.open(BytesIO(img)).convert('RGB')
        px = digest(im.tobytes())
        require(px not in pixels, (key, pixels.get(px)))
        pixels[px] = key
        h = dhash(im)
        if legacy:
            for k, other in visual:
                require((h ^ other).bit_count() > 7, ('inspect similar pair', key, k))
        visual.append((key,h))
        return px

    with ZipFile(FIELD) as z, ZipFile(LEGACY) as prior:
        files.update({n:z.read(n) for n in z.namelist() if n != 'index.json'})
        field = json.loads(z.read('index.json'))
        old = json.loads(prior.read('index.json'))
        require(old['field_zip'] == FIELD_SHA, 'wrong predecessor')
        for r in field['records']:
            p, split, key = r['profile'], r['split'], r['id']
            src = f'{p}/{split}/images/{key}.jpg'
            if p in ('pet','room'):
                track(key, split, files[src], [r['source_group'].casefold()], False)
            rows.append(dict(r, image=src, label=f'{p}/{split}/labels/{key}.txt', cohort='field'))
        for r in old['records']:
            if r['cohort'] == 'field':
                require(all(files[r[k]] == prior.read(r[k]) for k in ('image','label')), r['id'])
                continue
            require(r['split'] == 'train', r['id'])
            for k in ('image','label'):
                require(r[k] not in files, r[k])
                files[r[k]] = prior.read(r[k])
            rows.append(r)
        exclude.extend(old['legacy_not_exported'])

    face_path = 'pet/sources/face-points.json'
    face = json.loads(files[face_path])
    for task, cohort, items in [('room','room-development',room['records']), ('pet','pet-v2',pet['records']),
                                *[('pet',k,v) for k,v in pet['separate_evaluation'].items()]]:
        for r in items:
            key, split = r['image_id'], r['split']
            require(re.fullmatch(r'[\w-]+', key) and split in ('train','valid','test'), key)
            img = checked(r['source_path'], r['sha256'])
            if task == 'pet':
                credit = r['photo_credit']
                page, author = credit['OriginalLandingURL'], credit['Author']
                aliases = [r['source_author_group']]
                if cohort != 'pet-v2':
                    require(split == 'test', key)
                if not r['boxes']:
                    require(r['background_only_for'] == NAMES['pet'] and
                            all(r['background_review'][c]=='ABSENT_AFTER_VISUAL_REVIEW' for c in NAMES['pet']), key)
            else:
                page, author = r['source_page'], r['author_name']
                aliases = [r['group'].casefold()]
                require(r['review'] and r['boxes'], key)
            url = urlsplit(page)
            require(url.hostname in ('www.flickr.com','flickr.com'), page)
            aliases.extend(['flickr:'+unquote(url.path.split('/')[2]).casefold(), 'name:'+author.casefold().strip()])
            require(track(key, split, img, aliases, True) == r['pixel_sha256'], key)
            lines, classes = [], []
            for box in r['boxes']:
                idx = NAMES[task].index(box['class'])
                require(idx == box['class_id'], key)
                a,b,c,d = box['xyxy_normalized']
                require(0 <= a < c <= 1 and 0 <= b < d <= 1, key)
                line = f'{idx} {(a+c)/2:.9f} {(b+d)/2:.9f} {c-a:.9f} {d-b:.9f}\n'
                require(line not in lines, key)
                lines.append(line)
                classes.append(box['class'])
            label = ''.join(lines).encode()
            row = dict(id=key, profile=task, split=split, cohort=cohort, classes=classes,
                       image_sha256=r['sha256'], label_sha256=digest(label), groups=sorted(set(aliases)))
            if split != 'train':
                exclude.append(row)
                continue
            if task == 'pet':
                require(key not in face['points'], key)
                face['points'][key] = [None]*len(classes)
            row.update(image=f'{task}/train/images/{key}.jpg', label=f'{task}/train/labels/{key}.txt')
            require(row['image'] not in files and row['label'] not in files, key)
            files[row['image']], files[row['label']] = img, label
            rows.append(row)
    files[face_path] = json.dumps(face,indent=2).encode()

    require(len(rows)==591 and len(exclude)==94, 'partition')
    counts = {}
    for p in NAMES:
        counts[p] = {}
        for split in ('train','valid','test'):
            part = [r for r in rows if r['profile']==p and r['split']==split]
            counts[p][split] = dict(images=len(part), backgrounds=sum(not r['classes'] for r in part),
                                    boxes=Counter(c for r in part for c in r['classes']))
    meta = dict(parent=PARENT, pins=PINS, field_zip=FIELD_SHA, previous_zip=LEGACY_SHA,
                training_approved=False, accepted_for_deployment=False, counts=counts,
                records=rows, legacy_not_exported=exclude)
    files['index.json'] = (json.dumps(meta, sort_keys=True, indent=2)+'\n').encode()
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    files = build()
    with ZipFile(args.out,'x') as out:
        for n in sorted(files):
            out.writestr(ZipInfo(n), files[n])
    with ZipFile(args.out) as out:
        require(out.namelist()==sorted(files) and all(out.read(n)==v for n,v in files.items()),'readback')
    print(len(files), digest(files['index.json']), digest(args.out.read_bytes()))


if __name__ == '__main__':
    main()
