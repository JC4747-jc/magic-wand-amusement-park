"""Export six active datasets and add three reviewed planter boxes."""
import json
from io import BytesIO
from PIL import Image, ImageOps
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from extend_plant_near_20261217 import ROOT, pixels
from prepare_field_labels_20261217 import decode, digest, require, dhash

BASE = ROOT / 'seven-tree-far-20261218.zip'
OUT = ROOT / 'six-active-20261218.zip'
MANIFEST = Path('TrainingData/plant-window-20261218.json')
ARCHIVE = Path('Reports/plant-window-20261218/plant-window.zip')
PINS = {BASE: '92496673b75d2e9dacd4a214a63ddaf0712009af0c947434da46d2854842b676',
        MANIFEST: '94aeb52e07cb2064132bfe9c88ee03d6af4c6575b330c38721b48e3c39a91c75'}


def main():
    for path, pin in PINS.items():
        require(digest(path.read_bytes()) == pin, path)
    batch = json.loads(MANIFEST.read_bytes())
    require(digest(ARCHIVE.read_bytes()) == batch['archive_sha256'], ARCHIVE)
    photos = batch['records'] + batch['held']
    require(len({r['id'] for r in photos}) == len(photos) and batch['profile']=='plant', MANIFEST)
    with ZipFile(BASE) as src, ZipFile(ARCHIVE) as addon:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        active = {'plant','room','pet','tree','statue','bugs'}
        require(set(idx['counts']) == active | {'lighter'}, 'profiles')
        known = [pixels(src.read(r['image'])) for r in rows]
        files = {'plant/sources/plant-window-ATTRIBUTION.txt': addon.read('ATTRIBUTION.txt')}
        nearest = 65
        for r in batch['records']:
            key = r['image_id']
            split = r['split']
            require(r['class_name'] == 'PottedPlant' and split == 'train' and r['boxes_xyxy'], key)
            raw = Path(r['origin']).read_bytes()
            require(digest(raw) == batch['inputs'][r['origin']] == r['plant_manifest_sha256'], key)
            held = [t for t in json.loads(raw)['held'] if t['id'] == r['id']]
            require(len(held)==1 and held[0]['status']=='HOLD_NOT_NEGATIVE' and
                    all(held[0][k]==r[k] for k in ('author','source_page','license','sha256','url')), key)
            ip, lp = f'{split}/images/{key}.jpg', f'{split}/labels/{key}.txt'
            image, label = addon.read(ip), addon.read(lp)
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            classes = decode(label, r, 'plant', size)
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
                    decode(invalid, r, 'plant', size)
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
            files['plant/'+ip], files['plant/'+lp] = image, label
            rows.append(dict(id=key, profile='plant', split=split, cohort='field', batch='plant-window',
                             image='plant/'+ip, label='plant/'+lp, classes=classes, source_group=r['source_group'],
                             image_sha256=r['sha256'], label_sha256=r['label_sha256']))
        for split in ('train','valid','test'):
            selected = [r['classes'] for r in rows if r['profile']=='plant' and r['split']==split]
            idx['counts']['plant'][split] = dict(images=len(selected), backgrounds=selected.count([]),
                                                boxes=Counter(c for row in selected for c in row))
        require(idx['counts']['plant']=={"test":{"backgrounds":3,"boxes":{"PottedPlant":18},"images":11},"train":{"backgrounds":3,"boxes":{"PottedPlant":31},"images":22},"valid":{"backgrounds":1,"boxes":{"PottedPlant":15},"images":11}}, 'counts')
        # Leave the previous archive untouched. Only export the six active profiles.
        rows = [r for r in rows if r['profile'] in active]
        idx = dict(records=rows, counts={k:idx['counts'][k] for k in sorted(active)},
                   legacy_not_exported=idx['legacy_not_exported'])
        require(len(rows)==666 and sum(len(r['classes']) for r in rows)==769, 'active totals')
        idx.update(parent=batch['parent'], plant_window_inputs={p.as_posix():s for p,s in PINS.items()},
                   plant_window_nearest_dhash=nearest, training_approved=False, accepted_for_deployment=False)
        require(set(files).isdisjoint(src.namelist()) and len(files)==len(addon.namelist()), ARCHIVE)
        files['index.json'] = (json.dumps(idx,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
        keep = {k for k in src.namelist() if k.split('/')[0] in active}
        require(len(keep)==1367, 'active entries')
        if not OUT.exists():
            with ZipFile(OUT,'x') as dest:
                for k in sorted(keep | files.keys()):
                    dest.writestr(ZipInfo(k), files[k] if k in files else src.read(k))
        with ZipFile(OUT) as out:
            require(len(out.namelist()) == len(keep)+len(files) and set(out.namelist()) == keep | files.keys()
                    and not out.testzip(), OUT)
            for k in keep:
                require(out.read(k)==src.read(k), k)
            for k,data in files.items():
                require(out.read(k)==data, k)
            for r in rows:
                for field in ('image','label'):
                    require(digest(out.read(r[field])) == r[field+'_sha256'], r['id'])
            print(len(rows), len(out.namelist()), sum(len(r['classes']) for r in rows), nearest,
                  idx['counts']['plant'], digest(OUT.read_bytes()), digest(files['index.json']))
        report = Path('Reports/six-active-20261218')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()

