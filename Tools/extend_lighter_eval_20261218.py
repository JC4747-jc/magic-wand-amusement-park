"""Rebuild the pocket lighter evaluation extension from the verified seven-profile archive."""
import json
from io import BytesIO
from PIL import Image, ImageOps
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from extend_plant_near_20261217 import ROOT, pixels
from prepare_field_labels_20261217 import decode, digest, require, dhash

BASE = ROOT / 'seven-statue-eval-20261218.zip'
OUT = ROOT / 'seven-lighter-eval-20261218.zip'
MANIFEST = Path('TrainingData/lighter-eval-20261218.json')
ARCHIVE = Path('Reports/lighter-eval-20261218/lighter-eval.zip')
PINS = {BASE: '03394d186309e197f98fc0b800e2a7645a0bfbb3336d4d30ed6280a6a37404bc',
        MANIFEST: '9113387a525627dae5f42e90bd221afe51082f26527171bfe7ef37637c6bc0ba'}


def main():
    for path, pin in PINS.items():
        require(digest(path.read_bytes()) == pin, path)
    batch = json.loads(MANIFEST.read_bytes())
    require(digest(ARCHIVE.read_bytes()) == batch['archive_sha256'], ARCHIVE)
    photos = batch['records'] + batch['held']
    require(len({r['id'] for r in photos}) == len(photos) and batch['profile']=='lighter', MANIFEST)
    with ZipFile(BASE) as src, ZipFile(ARCHIVE) as addon:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        known = [pixels(src.read(r['image'])) for r in rows]
        files = {'lighter/sources/lighter-eval-ATTRIBUTION.txt': addon.read('ATTRIBUTION.txt')}
        nearest = 65
        for r in batch['records']:
            key = r['image_id']
            split = r['split']
            require(r['class_name'] == 'lighter' and split in ('valid','test') and r['boxes_xyxy'], key)
            ip, lp = f'{split}/images/{key}.jpg', f'{split}/labels/{key}.txt'
            image, label = addon.read(ip), addon.read(lp)
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            classes = decode(label, r, 'lighter', size)
            require(classes == r['box_classes'] and len(set(label.splitlines())) == len(classes), key)
            require(len(label.split()) == 5*len(classes), key)
            # Round-trip independently in pixel space.
            for line, expected in zip(label.splitlines(), r['boxes_xyxy']):
                _, x, y, w, h = map(float, line.split())
                coords = (x-w/2, y-h/2, x+w/2, y+h/2)
                require([round(t*n) for t,n in zip(coords,size*2)] == expected, key)
            corrupt = (b'', b'1'+label[1:], label+label, label[:1]+b' 0 0 1 1\n'+label.partition(b'\n')[2])
            for invalid in corrupt:
                try:
                    decode(invalid, r, 'lighter', size)
                except ValueError:
                    continue
                raise ValueError('corrupted label accepted: '+key)
            groups = {r['source_group'], 'author-name:' + r['author'].strip().casefold()}
            for prev in rows + idx['legacy_not_exported']:
                require(prev['id'] != key and r['sha256'] not in
                        (prev['image_sha256'], prev.get('source_sha256')), (key,prev['id']))
                require(groups.isdisjoint(prev.get('groups', [])) and
                        prev.get('source_group') not in groups, (key,prev['id']))
            with Image.open(BytesIO(image)) as im:
                mirrored = dhash(ImageOps.mirror(im.convert('RGB')))
            for prev, (_, old_rgb, old_dh) in zip(rows, known):
                diff = min((dh ^ old_dh).bit_count(), (mirrored ^ old_dh).bit_count())
                nearest = min(nearest, diff)
                require(rgb != old_rgb and diff > 5, (key, prev['id'], diff))
            known.append((size,rgb,dh))
            files['lighter/'+ip], files['lighter/'+lp] = image, label
            rows.append(dict(id=key, profile='lighter', split=split, cohort='field', batch='lighter-eval',
                             image='lighter/'+ip, label='lighter/'+lp, classes=classes, source_group=r['source_group'],
                             image_sha256=r['sha256'], label_sha256=r['label_sha256']))
        for split in ('valid','test'):
            selected = [r['classes'] for r in rows if r['profile']=='lighter' and r['split']==split]
            idx['counts']['lighter'][split] = dict(images=len(selected), backgrounds=selected.count([]),
                                                boxes=Counter(c for row in selected for c in row))
        require(idx['counts']['lighter']=={"test":{"backgrounds":2,"boxes":{"lighter":11},"images":13},"train":{"backgrounds":3,"boxes":{"lighter":43},"images":34},"valid":{"backgrounds":1,"boxes":{"lighter":11},"images":12}}, 'counts')
        idx.update(parent=batch['parent'], lighter_eval_inputs={p.as_posix():s for p,s in PINS.items()},
                   lighter_eval_nearest_dhash=nearest, training_approved=False, accepted_for_deployment=False)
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
                  idx['counts']['lighter'], digest(OUT.read_bytes()), digest(files['index.json']))
        report = Path('Reports/seven-lighter-eval-20261218')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()
