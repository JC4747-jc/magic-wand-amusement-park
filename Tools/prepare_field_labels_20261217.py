"""Rebuild class-scoped review datasets from pinned archives, without training."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PARENT = 'b5360833be06ea8934c47ae9750e5592b3243648'
NAMES = {'bugs': ['Cockroach', 'Spider'], 'plant': ['PottedPlant'],
         'room': ['chair', 'couch', 'bed', 'dining table'],
         'pet': ['Cat', 'Dog'],
         'tree': ['Tree'], 'statue': ['Statue', 'BronzeBeast'], 'lighter': ['lighter']}
BATCHES = {
    'bugs-context': ('bugs', 'reviewed-increment.zip', '4085def5f26c736590116ce588fb7f6be2b141e215157d97e9d5ea95613bce95'),
    'potted-context': ('plant', 'reviewed-potted-increment.zip', '837f4dd418956ecdef400bf124f7a2f8706592d6045d46b517b3debba55965c8'),
    'plant-group': ('plant', 'plants.zip', 'fbbf938fa9035aa7827710c341888b8a85623675d11621993f415cc39c1d6fb3'),
    'plant-home': ('plant', 'plant-home.zip', '0dc1b4db1eb497195aaa45ff171e3bd197b63067d1ec4143733f1600d99127fe'),
    'tree-context': ('tree', 'reviewed-tree-increment.zip', 'dbd826d0559f22d9064e2eb4f4d72fb3777500de18c6b9a177f860c1ca72f155'),
    'willow-field': ('tree', 'willow-field.zip', 'b8451f8d8bcfd23d28f1b1b9b3d01ea1aeb81bdf951a8f76a4a9890fd3943cf8'),
    'statue-outdoor': ('statue', 'statue-outdoor.zip', '6b02e51ef0c76196f40178d5f1886af3ba3352a34ebb40e1928d803868766e3d'),
}


def require(ok, context):
    if not ok:
        raise ValueError(str(context))


def digest(data):
    return sha256(data).hexdigest()


def dhash(image):
    thumb = image.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    return sum((thumb.getpixel((x, y)) > thumb.getpixel((x+1, y))) << (8*y+x)
               for y in range(8) for x in range(8))


def decode(labels, row, profile, size):
    expected = row.get('boxes_xyxy')
    if expected is None:
        expected = [row.get('box_normalized') or row.get('box')] if row.get('class_name') != 'Other' else []
    lines = labels.decode('ascii').splitlines()
    require(len(lines) == len(expected), row.get('image_id', row.get('key')))
    if not lines and (profile in ('tree', 'statue') or (profile == 'plant' and 'boxes_xyxy' in row and 'category' in row)):
        require(row.get('absent_classes') == NAMES[profile] and not labels, row['image_id'])
    if profile in ('room','pet'):
        require(len(row['box_classes']) == len(lines), row['image_id'])
        if not lines:
            require(row.get('absent_classes') == NAMES[profile] and not labels, row['image_id'])
        else:
            require('absent_classes' not in row, row['image_id'])
    if profile == 'pet':
        require(len(row['face_points']) == len(lines), row['image_id'])
        for (a,b,c,d), points in zip(expected, row['face_points']):
            if points is None:
                continue
            require(len(points) == 3 and all(a <= u <= c and b <= v <= d for u,v in points)
                    and points[1][0] < points[2][0], row['image_id'])
    classes = []
    for line, box in zip(lines, expected):
        idx, *fields = line.split()
        x, y, w, h = map(float, fields)
        cls = row['box_classes'][len(classes)] if profile in ('room','pet') else row.get('class_name', 'PottedPlant')
        require(idx == str(NAMES[profile].index(cls)), line)
        coords = (x-w/2, y-h/2, x+w/2, y+h/2)
        require(w > 0 and h > 0 and all(-1e-8 <= t <= 1+1e-8 for t in coords), line)
        target = box if 'box_normalized' in row else [v/d for v, d in zip(box, size*2)]
        require(len(target) == 4 and max(abs(a-b) for a,b in zip(coords, target)) < 2e-8, (line, target))
        classes.append(cls)
    return classes


def audit(include_willow=False, joint_review=False, include_vase=False, plant_test=False, lighter=False, desk=False, places=False, room=False, context=False, pet=False, outdoor=False, plant_background=False, room_more=False, figures=False, beasts=False, room_test=False, pet_mixed=False, pet_holdout=False):
    pet_mixed = pet_mixed or pet_holdout
    room_test = room_test or pet_mixed
    beasts = beasts or room_test
    figures = figures or beasts
    room_more = room_more or figures
    plant_background = plant_background or room_more
    outdoor = outdoor or plant_background
    pet = pet or outdoor
    context = context or pet
    room = room or context
    places = places or room
    desk = desk or places
    lighter = lighter or desk
    plant_test = plant_test or lighter
    include_vase = include_vase or plant_test
    joint_review = joint_review or include_vase
    batches = dict(BATCHES)
    parent, expected = PARENT, (65,3,162)
    if include_willow or joint_review:
        batches['willow-valid'] = ('tree', 'willow-valid.zip',
            '38e4fe0ad15973d2359c8b22536f96e69bd0e50249eae0853e8424f2a43f38d9')
        parent, expected = '6acd23227677fa93a37c4eb266209161e9fcf7a7', (69,3,189)
    if joint_review:
        batches['tree-isolation'] = ('tree', 'tree-isolation.zip',
            'f2a9b73ad884e1d7f352ac3001d4e6546558a458835c37c2c1fe1c0b0e1312b4')
        parent, expected = '83637a2be3f6853b807c7eb4f2b0e4088ea42748', (77,3,200)
    if include_vase:
        batches['plant-vase'] = ('plant', 'plant-vase.zip',
            '821b5c2a58511b2214808c77abe521a8ee19a7f6d767264ef5cec094b833f54c')
        parent, expected = 'ef0f2b643031a4bbf58aae42f016b2b8ea275902', (81,3,213)
    if plant_test:
        batches['plant-solo'] = ('plant', 'plant-solo.zip',
            '9ae0feb7bab7c3edd2b02bbe5d44c15f476d03e19f90d31b85d4bf2f6b805634')
        parent, expected = '6626a07dc5a69b651e1703d3c29cef93b7129272', (87,3,251)
    if lighter:
        batches['lighter-field'] = ('lighter', 'lighter-field.zip',
            '8f23b4af170deeecc5e6723b2a66331a85a76ae9fe8147e4b0e60268c9598e77')
        parent, expected = '895e0b8a6e9396fa39f4ab85fb7f005f25478a68', (107,3,279)
    if desk:
        batches['lighter-desk'] = ('lighter', 'lighter-desk.zip',
            'eb5621ef75eae5b09e0e41c0d27e55d03a88d75cd5ea88e47aa7a2c603838171')
        parent, expected = 'e568127de10a236ba03aadc8a27bd79bb3a4abbd', (119,3,301)
    if places:
        batches['statue-places'] = ('statue', 'statue-places.zip',
            'd557c8f7355decf302ab465d9c8ceb960783c7f59dc8ac88488f6dff5d278ad5')
        parent, expected = '578783b8f26b56ef596b9dd07fed394b833a4d74', (123,3,327)
    if room:
        batches['room-places'] = ('room', 'room-places.zip',
            '8a5000dd7eb67ed2dccb53602feea5146afbafa7b68722eef1afb7a4c072e7ae')
        parent, expected = '8d591d575a1fbcfca67d7f8325f43e06a45a9f64', (132,3,364)
    if context:
        batches['room-context'] = ('room', 'room-context.zip',
            '73578000160ba5f3af7b00f43825844eeb4acb21cba13315b5ae7456e6e33cf6')
        parent, expected = '77ce51d0044044e71d7f0564b824b2e708e047e6', (147,3,397)
    if pet:
        batches['pet-context'] = ('pet', 'pet-context.zip',
            '2e9f2d8c1cf583f503165b4c5a61b1e26ba3a227e08a6004b17a548c3bfd6839')
        parent, expected = 'b9e5ff0ff6cebe4a27375772bcad3e124ce878c6', (173,3,417)
    if outdoor:
        batches['tree-negative'] = ('tree', 'tree-negative.zip',
            '339ebf9cce2b58ef5775c69f9b49172da03e1054e7b21d54c319aeab6bc24194')
        batches['statue-negative'] = ('statue', 'statue-negative.zip',
            'fa161120b6a47ab4edc27180a72480c51e637981c82da46f9fe69b97c35ad9d4')
        parent, expected = '0c77a924f68197dfc77f17b69e5400b8dd1b60f1', (186,3,448)
    if plant_background:
        batches['plant-negative'] = ('plant', 'plant-negative.zip',
            'f54257affb8a7b74d1f194e97f919c90df759ba3ec9d1f010b315ab2388dd75a')
        parent, expected = '2bcff24fcb2540b63109ba842bfd2cdc7d0e3e76', (189,3,451)
    if room_more:
        batches['room-more'] = ('room', 'room-more.zip',
            '7e4d56791f76e729086260d43d89bcd14f956de0db8c0994c9eeaf1cfc6f17da')
        parent, expected = 'd0d982b658e5c232e84e8bd86ed6bdfc20b01d43', (203,3,474)
    if figures:
        batches['statue-figure'] = ('statue', 'statue-figure.zip',
            '0cf5eb4cf7e681c8be35e8299cd0167c30fd94f025707af630b95e396c241da6')
        parent, expected = '76d1d7f2a431c17ce66c2ba28a227af0bdda7f7f', (214,3,508)
    if beasts:
        batches['statue-beast'] = ('statue', 'statue-beast.zip',
            'd4b5a2cdde6753bdd5ea6ef19281264164e3ef9207a1802a9239185fa25eeef6')
        parent, expected = 'a9645fc31ef35ba26d3c177961416a920af35f00', (230,3,530)
    if room_test:
        batches['room-test'] = ('room', 'room-test.zip',
            '08199798503d30cf15913879cf690ebe58ca71353696328b2311d23405dce1b1')
        parent, expected = '72e288551778e37d33be64ee157d43b97728ad97', (239,3,567)
    if pet_mixed:
        batches['pet-mixed'] = ('pet', 'pet-mixed.zip',
            'f486d05aa47ddc3cfb534847da95fb02ea20b3a577840d830a79680fa7772a9f')
        parent, expected = '1e06e81c368d6615053df66063c6f084350c4fe5', (264,3,568)
    if pet_holdout:
        batches['pet-holdout'] = ('pet', 'pet-holdout.zip',
            '8c51505929d06e7184afa59c899ecc5af81c0106a7e5bc8fc612e479ab628822')
        parent, expected = '37fab0a8ac180d0737697b1181e940b9abeb3031', (280,3,571)
    inputs, pairs, files, raw, held, pixels, hashes, repeats = {}, {}, {}, {}, {}, {}, {}, []
    groups = defaultdict(set)
    padded_matches = []
    closest = (65, '', '')
    for batch, (profile, archive, pin) in batches.items():
        stem = batch + '-20261217'
        meta = Path('TrainingData') / (stem+'.json')
        path = Path('Reports') / stem / archive
        # Source commits contain both CRLF and LF files. Permit checkout EOL conversion only.
        buf = (ROOT/meta).read_bytes().replace(b'\r\n', b'\n')
        require(pin in (digest(buf), digest(buf.replace(b'\n', b'\r\n'))), meta)
        data = json.loads(buf)
        if profile == 'pet':
            dest = 'pet/sources/face-points.json'
            points = json.loads(files[dest])['points'] if dest in files else {}
            for record in data['records']:
                require(record['image_id'] not in points, record['image_id'])
                points[record['image_id']] = record['face_points']
            files[dest] = json.dumps({
                'scope': 'Monocular pixel hints per box, null if uncertain. Not stereo truth.',
                'order': ['nose', 'screen-left eye', 'screen-right eye'],
                'points': points
            }, indent=2).encode()
        blob = (ROOT/path).read_bytes()
        require(digest(blob) == data['archive_sha256'], path)
        inputs[meta.as_posix()] = pin
        inputs[path.as_posix()] = digest(blob)
        for r in data.get('held', data.get('held_photos', [])):
            require(r['sha256'] not in held, ('duplicate HOLD', r['sha256']))
            held[r['sha256']] = batch
        with zipfile.ZipFile(BytesIO(blob)) as z:
            names = set(z.namelist())
            require(len(names) == len(z.namelist()) and z.testzip() is None, path)
            members = set()
            for r in data['records']:
                key, split = r.get('image_id', r.get('key')), r['split']
                if batch == 'plant-negative':
                    require(split == 'test' and r['absent_classes'] == NAMES[profile], key)
                if batch in ('tree-negative', 'statue-negative', 'plant-negative'):
                    require(r['source_group'] not in groups and r['boxes_xyxy'] == []
                            and r['class_name'] == 'Other', key)
                if profile == 'pet':
                    require(r['source_group'] not in groups, key)
                if profile == 'room':
                    require(r['source_group'] not in groups and (r['box_classes'] or batch == 'room-context'), key)
                if batch == 'statue-figure':
                    require(r['source_group'] not in groups and r['class_name'] == 'Statue'
                            and r['boxes_xyxy'] and r['category'] and r['review'], key)
                if batch == 'statue-beast':
                    require(r['source_group'] not in groups and r['class_name'] == 'BronzeBeast'
                            and r['boxes_xyxy'] and r['category'].startswith('Bronze statues of ') and r['review'], key)
                if batch == 'room-test':
                    require(r['source_group'] not in groups and split == 'test'
                            and r['boxes_xyxy'] and set(r['box_classes']).intersection(('couch','dining table')) and r['review'], key)
                if batch == 'pet-mixed':
                    require(r['source_group'] not in groups and split == 'train'
                            and r['boxes_xyxy'] and set(r['box_classes']).intersection(('Cat','Dog')) and r['review'], key)
                if batch == 'pet-holdout':
                    require(r['source_group'] not in groups and split in ('valid','test')
                            and r['boxes_xyxy'] and set(r['box_classes']) == set(NAMES['pet']) and r['review'], key)
                if batch == 'statue-places':
                    require(split in ('valid','test') and r['source_group'] not in groups, key)
                if batch == 'plant-solo':
                    require(split == 'test' and r['source_group'] not in groups, key)
                if batch in ('lighter-field', 'lighter-desk'):
                    require(r['source_group'] not in groups and r['class_name']=='lighter', key)
                require(split in ('train','valid','test'), split)
                jpg, txt = f'{split}/images/{key}.jpg', f'{split}/labels/{key}.txt'
                members.update([jpg, txt])
                image, label = z.read(jpg), z.read(txt)
                require(digest(image) == r.get('camera_sha256', r['sha256']) and
                        digest(label) == r['label_sha256'], key)
                with Image.open(BytesIO(image)) as im:
                    require(im.format == 'JPEG' and im.getexif().get(274, 1) == 1, key)
                    size = im.size
                    pix = digest(str(size).encode() + im.convert('RGB').tobytes())
                    full = dhash(im)
                    if profile == 'bugs':
                        x,y,w,h = r['content_rect']
                        require(0 <= x < x+w <= size[0] and 0 <= y < y+h <= size[1], key)
                        dh = dhash(im.crop((x,y,x+w,y+h)))
                    else:
                        dh = full
                classes = decode(label, r, profile, size)
                source = r.get('source', r)
                source_hash = source['sha256']
                group = r.get('source_group') or 'author-name:' + r['author'].casefold()
                record = dict(profile=profile, split=split, id=key, classes=classes,
                              source_group=group, source_sha256=source_hash,
                              image_sha256=digest(image), label_sha256=digest(label))
                if key in pairs:
                    require(batch == 'plant-group' and pairs[key]['batch'] == 'potted-context'
                            and pairs[key] == dict(record, batch='potted-context'), key)
                    repeats.append(key)
                else:
                    require(source_hash not in raw and pix not in pixels, ('duplicate', key))
                    raw[source_hash], pixels[pix] = key, key
                    for other, (old, frame) in hashes.items():
                        distance = (dh ^ old).bit_count()
                        closest = min(closest, (distance, key, other))
                        if (full ^ frame).bit_count() <= 5:
                            padded_matches.append([key, other, (full ^ frame).bit_count(), distance])
                    hashes[key] = dh, full
                groups[group].add(split)
                pairs[key] = dict(record, batch=batch)
                files[f'{profile}/{jpg}'] = image
                files[f'{profile}/{txt}'] = label
            require(members == {n for n in names if '/' in n} and len(members)==2*len(data['records']), path)
            if batch != 'potted-context':
                notice = 'ATTRIBUTION.txt' if 'ATTRIBUTION.txt' in names else 'review.json'
                files[f'{profile}/sources/{batch}-{notice}'] = z.read(notice)
    mixed = {k:sorted(v) for k,v in groups.items() if len(v)>1}
    require(not mixed, mixed)
    require(not (held.keys() & (raw.keys() | {r['image_sha256'] for r in pairs.values()})), 'HOLD conflict')
    require(closest[0]>5, closest)
    require((len(pairs),len(repeats),len(held))==expected, 'unexpected totals')
    extra = {}
    if joint_review:
        key = 'geo-6153245'
        row = pairs.pop(key)
        require((row['profile'], row['split'], row['source_group']) ==
                ('tree','test','author-name:brian deegan'), row)
        del files[f'tree/test/images/{key}.jpg'], files[f'tree/test/labels/{key}.txt']
        groups = {r['source_group'] for r in pairs.values()}
        extra = dict(excluded=[dict(row, reason='Geograph profile 123467 also supplied statue train geograph-7751549')],
                     similarity_scope=f'{expected[0]} pairs before exclusion')
    counts = {}
    for profile in NAMES:
        if profile == 'pet' and not pet:
            continue
        if profile == 'room' and not room:
            continue
        if profile == 'lighter' and not lighter:
            continue
        counts[profile] = {}
        for split in ('train','valid','test'):
            rows = [r for r in pairs.values() if r['profile']==profile and r['split']==split]
            require(rows, (profile, split))
            if plant_background or profile in ('room','pet') or (outdoor and profile in ('tree','statue')):
                require({c for r in rows for c in r['classes']} == set(NAMES[profile]), split)
                if context:
                    require(any(not r['classes'] for r in rows), ('missing background', profile, split))
            counts[profile][split] = dict(images=len(rows), backgrounds=sum(not r['classes'] for r in rows),
                                          boxes=Counter(c for r in rows for c in r['classes']))
    return dict(parent=parent, inputs=inputs, counts=counts, omitted_repeats=repeats,
                held=len(held), source_groups=len(groups), mixed_groups=mixed, nearest_content_dhash=closest,
                full_frame_matches=padded_matches,
                training_approved=False, records=list(pairs.values()), **extra), files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='New, empty-location output directory')
    parser.add_argument('--include-willow', action='store_true', help='Include the eighth validation batch')
    parser.add_argument('--portable', type=Path, help='Create a new portable ZIP with relative paths')
    parser.add_argument('--joint-review', action='store_true', help='Combine nine batches with cross-task exclusions')
    parser.add_argument('--include-vase', action='store_true', help='Include joint review and indoor plant/background batch')
    parser.add_argument('--plant-test', action='store_true', help='Include ten batches and held-out PottedPlant photos')
    parser.add_argument('--lighter', action='store_true', help='Include eleven batches and separate lighter detection data')
    parser.add_argument('--desk', action='store_true', help='Include twelve batches and lighter context/negative pairs')
    parser.add_argument('--places', action='store_true', help='Include thirteen batches and four sculpture evaluation pairs')
    parser.add_argument('--room', action='store_true', help='Include fourteen batches and multi-class room labels')
    parser.add_argument('--context', action='store_true', help='Include fifteen batches and room positives and negatives')
    parser.add_argument('--pet', action='store_true', help='Include sixteen batches and pet context with monocular references')
    parser.add_argument('--plant-background', action='store_true', help='Include held-out cut flowers and require background coverage for every split')
    parser.add_argument('--room-more', action='store_true', help='Include the additional multi-object furniture photos')
    parser.add_argument('--figures', action='store_true', help='Include additional stone figure annotations')
    parser.add_argument('--beasts', action='store_true', help='Include additional bronze animal annotations')
    parser.add_argument('--room-test', action='store_true', help='Include additional held-out couch and dining table annotations')
    parser.add_argument('--pet-mixed', action='store_true', help='Include additional training cat and dog annotations')
    parser.add_argument('--pet-holdout', action='store_true', help='Include additional held-out mixed cat and dog annotations')
    parser.add_argument('--outdoor', action='store_true', help='Include seventeen batches and outdoor negatives for tree and statue')
    args = parser.parse_args()
    result, files = audit(args.include_willow, args.joint_review, args.include_vase, args.plant_test, args.lighter, args.desk, args.places, args.room, args.context, args.pet, args.outdoor, args.plant_background, args.room_more, args.figures, args.beasts, args.room_test, args.pet_mixed, args.pet_holdout)
    index = (json.dumps(result, indent=2, ensure_ascii=False)+'\n').encode()
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','inputs')}))
    print('index SHA256', digest(index))
    files['index.json'] = index
    for profile in result['counts']:
        classes = NAMES[profile]
        config = 'train: train/images\nval: valid/images\ntest: test/images\nnames: '+json.dumps(classes)+'\n'
        files[f'{profile}/data.yaml'] = config.encode()
    if args.portable:
        with zipfile.ZipFile(args.portable,'x') as z:
            for name, payload in sorted(files.items()):
                z.writestr(zipfile.ZipInfo(name),payload)
        with zipfile.ZipFile(args.portable) as z:
            require(len(z.namelist())==len(files) and z.testzip() is None, args.portable)
            for name,payload in files.items():
                require(z.read(name)==payload,name)
        print('ZIP SHA256',digest(args.portable.read_bytes()))
    if args.out is None:
        return
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for profile in result['counts']:
        header = 'path: '+json.dumps((out/profile).as_posix(),ensure_ascii=False)+'\n'
        files[f'{profile}/data.yaml'] = header.encode()+files[f'{profile}/data.yaml']
    for name, payload in files.items():
        target = out/name
        target.parent.mkdir(exist_ok=True, parents=True)
        with target.open('xb') as stream:
            stream.write(payload)
        require(target.read_bytes()==payload, name)
    print('Verified files:',len(files))


if __name__ == '__main__':
    main()
