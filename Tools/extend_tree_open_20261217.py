"""Rebuild the isolated tree training extension from the verified seven-profile archive."""
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from extend_plant_near_20261217 import ROOT, pixels
from prepare_field_labels_20261217 import decode, digest, require

BASE = ROOT / 'seven-plant-20261217.zip'
OUT = ROOT / 'seven-tree-20261217.zip'
MANIFEST = Path('TrainingData/tree-open-20261217.json')
ARCHIVE = Path('Reports/tree-open-20261217/tree-open.zip')
PINS = {BASE: 'dfa6fa00e2df9a24cb2c18c042d4f98bfd7bd563484bb8e781ef39a0242db124',
        MANIFEST: '9801a5eee7888c1a9c64253a05b06a23d13f9396111ec02f9c0c59d4a433ebe2'}


def main():
    for path, pin in PINS.items():
        require(digest(path.read_bytes()) == pin, path)
    batch = json.loads(MANIFEST.read_bytes())
    require(digest(ARCHIVE.read_bytes()) == batch['archive_sha256'], ARCHIVE)
    with ZipFile(BASE) as src, ZipFile(ARCHIVE) as addon:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        known = [pixels(src.read(r['image'])) for r in rows]
        files = {'tree/sources/tree-open-ATTRIBUTION.txt': addon.read('ATTRIBUTION.txt')}
        nearest = 65
        for r in batch['records']:
            key = r['image_id']
            require(r['split'] == 'train' and r['class_name'] == 'Tree', key)
            ip, lp = f'train/images/{key}.jpg', f'train/labels/{key}.txt'
            image, label = addon.read(ip), addon.read(lp)
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            classes = decode(label, r, 'tree', size)
            require(classes and classes == r['box_classes'], key)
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
            files['tree/'+ip], files['tree/'+lp] = image, label
            rows.append(dict(id=key, profile='tree', split='train', cohort='field', batch='tree-open',
                             image='tree/'+ip, label='tree/'+lp, classes=classes, source_group=r['source_group'],
                             image_sha256=r['sha256'], label_sha256=r['label_sha256']))
        train = [r['classes'] for r in rows if r['profile']=='tree' and r['split']=='train']
        idx['counts']['tree']['train'] = dict(images=len(train), backgrounds=train.count([]),
                                              boxes=Counter(c for row in train for c in row))
        idx.update(parent=batch['parent'], tree_inputs={p.as_posix():s for p,s in PINS.items()},
                   tree_nearest_dhash=nearest, training_approved=False, accepted_for_deployment=False)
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
                  idx['counts']['tree'], digest(OUT.read_bytes()), digest(files['index.json']))
        report = Path('Reports/seven-tree-20261217')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()
