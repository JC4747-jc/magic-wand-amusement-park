"""Append only reviewed PottedPlant training examples to the pinned seven-profile export."""
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from PIL import Image
from prepare_field_labels_20261217 import digest, require, dhash, decode

ROOT = Path('.codex-tmp/yolo-training')
OI = ROOT / 'openimages-review'
OUT = ROOT / 'seven-plant-20261217.zip'
PINS = {
    ROOT / 'seven-profiles-20261217.zip': 'b6ef098a147172c62a57f0959c3187b4234ba6a7cf01760c0a895d411ec39b74',
    Path('TrainingData/plant-near-20261217.json'): 'd78a14eb68d1e1e99e638c58addf3d9a41668b034caf4d4e02365211e4b6f3e3',
    Path('TrainingData/room-test-20261217.json'): '08199798503d30cf15913879cf690ebe58ca71353696328b2311d23405dce1b1',
    Path('TrainingData/pottedplant-local-review-v1.json'): '733d3bb3a482a479bb6bfbc7664395478fe936454db530af87bfa548baf887d3',
    Path('TrainingData/pottedplant-local-review-v2.json'): '0a851ba905163599477211e49fc377ee4bcb0a0f1be724b88fe0a547c7b05bb5',
    OI / 'potted-p40.json': '10f18af70fd3e9e6eadbfbf8fd939d974889177331914f9f6f516be3de20fc89',
}


def pixels(data):
    with Image.open(io.BytesIO(data)) as src:
        im = src.convert('RGB')
        return im.size, digest(im.tobytes()), dhash(im)


def main():
    for path, expected in PINS.items():
        require(digest(path.read_bytes()) == expected, path)
    base, *paths = PINS
    batch, room, first, second, meta = [json.loads(p.read_bytes()) for p in paths]
    archive = Path('Reports/plant-near-20261217/plant-near.zip')
    require(digest(archive.read_bytes()) == batch['archive_sha256'], archive)
    held = next(r for r in room['held'] if r['id'] == 41981804)
    require(held['sha256'] == next(r['sha256'] for r in batch['records'] if r['id'] == held['id']), held)
    additions = []
    with ZipFile(archive) as z:
        credit = z.read('ATTRIBUTION.txt')
        for r in batch['records']:
            key = r['image_id']
            require(r['split'] == 'train', key)
            additions.append((r, z.read(f'train/images/{key}.jpg'), z.read(f'train/labels/{key}.txt')))
    for source, key in [(first,'3f26f78e96430d20'), (second,'133667cd04b760e7')]:
        old = next(r for r in source['records'] if r['image_id'] == key)
        info = next(r['official_metadata'] for r in meta['records'] if r['image_id'] == key)
        image = (OI / 'images' / (key+'.jpg')).read_bytes()
        (w,h), _, _ = pixels(image)
        box, = old['boxes']
        require(box['class'] == 'PottedPlant' and info['ImageID'] == key, key)
        a,b,c,d = box['xyxy_pixels']
        label = f'0 {(a+c)/(2*w):.9f} {(b+d)/(2*h):.9f} {(c-a)/w:.9f} {(d-b)/h:.9f}\n'.encode()
        group = 'flickr:' + info['AuthorProfileURL'].strip('/').split('/')[-1].casefold()
        additions.append((dict(image_id=key, sha256=old['image_sha256'], label_sha256=digest(label),
                               author=info['Author'], source_group=group, boxes_xyxy=[[a,b,c,d]],
                               box_classes=['PottedPlant'], size=[w,h]), image, label))
        credit += (' | '.join([key, info['Title'], info['Author'], info['OriginalLandingURL'], info['License']])+'\n').encode()

    files = {'plant/sources/plant-near-ATTRIBUTION.txt':credit}
    with ZipFile(base) as src:
        idx = json.loads(src.read('index.json'))
        rows = idx['records']
        seen = [pixels(src.read(r['image'])) for r in rows]
        stats = idx['counts']['plant']['train']
        for r, image, label in additions:
            key, group = r['image_id'], r['source_group']
            aliases = {group, 'author-name:'+r['author'].strip().casefold()}
            require(digest(image) == r['sha256'] and digest(label) == r['label_sha256'], key)
            for prev in rows + idx['legacy_not_exported']:
                require(key != prev['id'] and r['sha256'] not in (prev['image_sha256'], prev.get('source_sha256')), key)
                require(aliases.isdisjoint(prev.get('groups', [])) and prev.get('source_group') not in aliases, (key,prev['id']))
            size, rgb, dh = pixels(image)
            require(list(size) == r['size'], key)
            for prev, (_, other, h) in zip(rows, seen):
                require(rgb != other and (dh ^ h).bit_count() > 5, (key,prev['id']))
            seen.append((size,rgb,dh))
            classes = decode(label, r, 'plant', size)
            require(classes == r['box_classes'], key)
            ip, lp = f'plant/train/images/{key}.jpg', f'plant/train/labels/{key}.txt'
            files[ip], files[lp] = image, label
            rows.append(dict(id=key, profile='plant', cohort='field' if key.startswith('commons-') else 'legacy',
                             source_group=group, batch='plant-near', split='train', image=ip, label=lp,
                             classes=classes, image_sha256=digest(image), label_sha256=digest(label)))
            stats['images'] += 1
            stats['boxes']['PottedPlant'] += len(classes)
            stats['backgrounds'] += int(not classes)
        require(stats == dict(images=20, backgrounds=3, boxes=dict(PottedPlant=28)), stats)
        idx.update(parent=batch['parent'], extension_inputs={p.as_posix():s for p,s in PINS.items()},
                   training_approved=False, accepted_for_deployment=False)
        require(set(files).isdisjoint(src.namelist()), 'collision')
        files['index.json'] = (json.dumps(idx, ensure_ascii=False, indent=2, sort_keys=True)+'\n').encode()
        unchanged = set(src.namelist()) - {'index.json'}
        if not OUT.exists():
            with ZipFile(OUT,'x') as dest:
                for name in sorted(unchanged | files.keys()):
                    dest.writestr(ZipInfo(name), files[name] if name in files else src.read(name))
        with ZipFile(OUT) as check:
            require(len(check.namelist()) == len(unchanged)+len(files), OUT)
            for name in unchanged:
                require(check.read(name) == src.read(name), name)
            for name, data in files.items():
                require(check.read(name) == data, name)
            for r in rows:
                require(digest(check.read(r['image'])) == r['image_sha256'] and
                        digest(check.read(r['label'])) == r['label_sha256'], r['id'])
            print(len(rows), len(check.namelist()), sum(len(r['classes']) for r in rows),
                  sum(not r['classes'] for r in rows), digest(OUT.read_bytes()), digest(files['index.json']))
        report = Path('Reports/seven-plant-20261217')
        report.mkdir(exist_ok=True)
        (report/'index.json').write_bytes(files['index.json'])


if __name__ == '__main__':
    main()
