"""Check orientation, bounds, exact and mirror duplicates across evaluation splits."""
import io, json, hashlib, zipfile, itertools
import warnings
from collections import Counter
from PIL import Image, ImageOps
from prepare_field_labels_20261217 import dhash
from pathlib import Path

path = Path('.codex-tmp/yolo-training/seven-statue-far-20261218.zip')
with path.open('rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest() != 'daf859588f4fdc0ad4663e8e407a442da07d600e9a5262163ad1e14c450402f1':
        raise ValueError(path)
with zipfile.ZipFile(path) as z:
    rows = json.loads(z.read('index.json'))['records']
    seen, issues, counts = [], [], Counter()
    for r in rows:
        key = r['id']
        with warnings.catch_warnings(record=True) as log:
            warnings.simplefilter('always')
            im = Image.open(io.BytesIO(z.read(r['image'])))
            if im.getexif().get(274,1) != 1:
                issues.append(['orientation',key])
            for w in log:
                issues.append(['metadata',key,str(w.message)])
        lines = z.read(r['label']).splitlines()
        if len(lines) != len(r['classes']) or len(lines) != len(set(lines)):
            issues.append(['count/duplicate',key])
        for line in lines:
            c,x,y,w,h = map(float,line.split())
            margin = min(x-w/2,y-h/2,1-x-w/2,1-y-h/2)
            if not (w>0 and h>0 and margin>=-0.000001 and c>=0 and c.is_integer()):
                issues.append(['bounds',key])
            counts['edge'] += margin <= 0.000001
            counts['boxes'] += 1
        rgb = im.convert('RGB')
        flip = ImageOps.mirror(rgb)
        hashes = {(im.size,hashlib.sha256(img.tobytes()).digest()) for img in (rgb,flip)}
        groups = set(r.get('groups',[])) | {r.get('source_group'),r.get('site_group'),r.get('source_sha256'),r['image_sha256'],key}
        groups.discard(None)
        seen.append((r, hashes, groups, dhash(rgb), dhash(flip)))
    for (a,ah,ag,ad,af),(b,bh,bg,bd,bf) in itertools.combinations(seen,2):
        if a['split']==b['split']:
            continue
        counts['pairs']+=1
        pair = [a['id'],b['id']]
        if ah & bh or ag & bg:
            issues.append(['exact/group',*pair,sorted(ag & bg)])
        dist = min((ad^bd).bit_count(),(af^bd).bit_count(),(ad^bf).bit_count(),(af^bf).bit_count())
        if dist<=5:
            issues.append(['review',*pair,dist])
print(json.dumps(dict(images=len(rows),counts=counts,flags=issues),indent=2))

