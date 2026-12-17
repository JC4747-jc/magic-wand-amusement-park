"""Rebuild the portable lighter training extension from the verified seven-profile archive."""
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from extend_plant_near_20261217 import ROOT, pixels
from prepare_field_labels_20261217 import decode, digest, require

BASE = ROOT / 'seven-tree-20261217.zip'
OUT = ROOT / 'seven-lighter-20261218.zip'
MANIFEST = Path('TrainingData/lighter-scale-20261217.json')
ARCHIVE = Path('Reports/lighter-scale-20261217/lighter-scale.zip')
PINS = {BASE: '5b6ab03cb09b28d493c8f77579243f99d11aaf14049e3cf6b476bd498740db46',
        MANIFEST: 'cfae659ad3528b4dc116a4867727d840b5dd84c4d287b183b469c75aeed30666'}


def main():
    for path, pin in PINS.items():
        require(digest(path.read_bytes()) == pin, path)
    batch = json.loads(MANIFEST.read_bytes())
    require(digest(ARCHIVE.read_bytes()) == batch['archive_sha256'], ARCHIVE)
    require(len(batch['records']) == 17 and len(batch['held']) == 27, MANIFEST)
    require(len({r['id'] for r in batch['records'] + batch['held']}) == 44, 'duplicate id')
    with ZipFile(BASE) as src, ZipFile(ARCHIVE) as addon:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        known = [pixels(src.read(r['image'])) for r in rows]
        files = {'lighter/sources/lighter-scale-ATTRIBUTION.txt': addon.read('ATTRIBUTION.txt')}
        nearest = 65
        for r in batch['records']:
            key = r['image_id']
            require(r['split'] == 'train' and r['class_name'] == 'lighter', key)
            ip, lp = f'train/images/{key}.jpg', f'train/labels/{key}.txt'
            image, label = addon.read(ip), addon.read(lp)
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            classes = decode(label, r, 'lighter', size)
            require(classes == ['lighter'] == r['box_classes'], key)
            require(label.startswith(b'0 ') and len(label.split()) == 5, key)
            for invalid in (b'', b'1'+label[1:], label+label, b'0 0 0 1 1\n'):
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
            for prev, (_, old_rgb, old_dh) in zip(rows, known):
                diff = (dh ^ old_dh).bit_count()
                nearest = min(nearest, diff)
                require(rgb != old_rgb and diff > 5, (key, prev['id'], diff))
            known.append((size,rgb,dh))
            files['lighter/'+ip], files['lighter/'+lp] = image, label
            rows.append(dict(id=key, profile='lighter', split='train', cohort='field', batch='lighter-scale',
                             image='lighter/'+ip, label='lighter/'+lp, classes=classes, source_group=r['source_group'],
                             image_sha256=r['sha256'], label_sha256=r['label_sha256']))
        train = [r['classes'] for r in rows if r['profile']=='lighter' and r['split']=='train']
        idx['counts']['lighter']['train'] = dict(images=len(train), backgrounds=train.count([]),
                                              boxes=Counter(c for row in train for c in row))
        require(idx['counts']['lighter']['train'] == dict(images=34,boxes={'lighter':43},backgrounds=3), 'counts')
        idx.update(parent=batch['parent'], lighter_inputs={p.as_posix():s for p,s in PINS.items()},
                   lighter_nearest_dhash=nearest, training_approved=False, accepted_for_deployment=False)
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
        report = Path('Reports/seven-lighter-20261218')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()
