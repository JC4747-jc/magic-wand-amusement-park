"""Rebuild the room furniture training extension from the verified seven-profile archive."""
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from extend_plant_near_20261217 import ROOT, pixels
from prepare_field_labels_20261217 import decode, digest, require

BASE = ROOT / 'seven-lighter-20261218.zip'
OUT = ROOT / 'seven-room-20261218.zip'
MANIFEST = Path('TrainingData/room-home-20261218.json')
ARCHIVE = Path('Reports/room-home-20261218/room-home.zip')
PINS = {BASE: 'cb6bf4ca6062d7c763733c39f6e8fedc822dbf8ca637f275c7e21af8df2b9b76',
        MANIFEST: 'c58fb5ad72aa7218501dba680ae1acfdfa42ee5afe89eedb4b8c5a90fef0f2d0'}


def main():
    for path, pin in PINS.items():
        require(digest(path.read_bytes()) == pin, path)
    batch = json.loads(MANIFEST.read_bytes())
    require(digest(ARCHIVE.read_bytes()) == batch['archive_sha256'], ARCHIVE)
    photos = batch['records'] + batch['held']
    require(len({r['id'] for r in photos}) == len(photos) and batch['profile']=='room', MANIFEST)
    with ZipFile(BASE) as src, ZipFile(ARCHIVE) as addon:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        known = [pixels(src.read(r['image'])) for r in rows]
        files = {'room/sources/room-home-ATTRIBUTION.txt': addon.read('ATTRIBUTION.txt')}
        nearest = 65
        for r in batch['records']:
            key = r['image_id']
            require(r['split'] == 'train' and 'boxes_xyxy' in r, key)
            ip, lp = f'train/images/{key}.jpg', f'train/labels/{key}.txt'
            image, label = addon.read(ip), addon.read(lp)
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            classes = decode(label, r, 'room', size)
            require(classes == r['box_classes'] and len(set(label.splitlines())) == len(classes), key)
            require(len(label.split()) == 5*len(classes), key)
            # Round-trip independently in pixel space, including partially occluded chairs.
            for line, expected in zip(label.splitlines(), r['boxes_xyxy']):
                _, x, y, w, h = map(float, line.split())
                coords = (x-w/2, y-h/2, x+w/2, y+h/2)
                require([round(t*n) for t,n in zip(coords,size*2)] == expected, key)
            corrupt = (b'', b'4'+label[1:], label+label, label[:1]+b' 0 0 1 1\n'+label.partition(b'\n')[2])
            if not classes:
                require(label == b'', key)
                corrupt = (b'0 0.5 0.5 0.4 0.4\n',)
            for invalid in corrupt:
                try:
                    decode(invalid, r, 'room', size)
                except ValueError:
                    continue
                raise ValueError('corrupted label accepted: '+key)
            groups = {r['source_group'], 'author-name:' + r['author'].strip().casefold()}
            for prev in rows + idx['legacy_not_exported']:
                require(prev['id'] != key and r['sha256'] not in
                        (prev['image_sha256'], prev.get('source_sha256')), (key,prev['id']))
                require(groups.isdisjoint(prev.get('groups', [])) and
                        prev.get('source_group') not in groups, (key,prev['id']))
            for prev, (_, old_rgb, old_dh) in zip(rows, known):
                diff = (dh ^ old_dh).bit_count()
                nearest = min(nearest, diff)
                require(rgb != old_rgb and diff > 5, (key, prev['id'], diff))
            known.append((size,rgb,dh))
            files['room/'+ip], files['room/'+lp] = image, label
            rows.append(dict(id=key, profile='room', split='train', cohort='field', batch='room-home',
                             image='room/'+ip, label='room/'+lp, classes=classes, source_group=r['source_group'],
                             image_sha256=r['sha256'], label_sha256=r['label_sha256']))
        train = [r['classes'] for r in rows if r['profile']=='room' and r['split']=='train']
        idx['counts']['room']['train'] = dict(images=len(train), backgrounds=train.count([]),
                                              boxes=Counter(c for row in train for c in row))
        require(idx['counts']['room']['train'] == dict(images=63, backgrounds=3,
                boxes={'chair':64, 'bed':24, 'couch':24, 'dining table':18}), 'counts')
        idx.update(parent=batch['parent'], room_inputs={p.as_posix():s for p,s in PINS.items()},
                   room_nearest_dhash=nearest, training_approved=False, accepted_for_deployment=False)
        require(set(files).isdisjoint(src.namelist()) and len(files)==len(addon.namelist()), ARCHIVE)
        files['index.json'] = (json.dumps(idx,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
        keep = set(src.namelist()) - {'index.json'}
        if not OUT.exists():
            with ZipFile(OUT,'x') as dest:
                for k in sorted(keep | files.keys()):
                    dest.writestr(ZipInfo(k), files[k] if k in files else src.read(k))
        with ZipFile(OUT) as out:
            require(len(out.namelist()) == len(keep)+len(files), OUT)
            for k in keep:
                require(out.read(k)==src.read(k), k)
            for k,data in files.items():
                require(out.read(k)==data, k)
            for r in rows:
                for field in ('image','label'):
                    require(digest(out.read(r[field])) == r[field+'_sha256'], r['id'])
            print(len(rows), len(out.namelist()), sum(len(r['classes']) for r in rows), nearest,
                  idx['counts']['room'], digest(OUT.read_bytes()), digest(files['index.json']))
        report = Path('Reports/seven-room-20261218')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()
