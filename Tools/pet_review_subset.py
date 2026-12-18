"""Build a local review-only subset from the R2 archive. No actual training."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import json, hashlib
from collections import Counter

if not __debug__:
    raise RuntimeError('Assertions required')
base = Path('Reports/pet-errors-20261218')
local = Path('.codex-tmp/pet-train-errors')
local.mkdir(exist_ok=True)
sha = lambda b:hashlib.sha256(b).hexdigest()
notes = json.loads((base/'notes.json').read_bytes())
errors = (base/'errors.json').read_bytes()
coverage = Path('Reports/six-review-674-20261218/coverage.json').read_bytes()
assert sha(errors)==notes['errors'] and sha(coverage)==notes['coverage']
rows = json.loads(coverage)['rows']
review = {}
for n,e in zip(notes['rows'],json.loads(errors)['errors'],strict=True):
    r=rows[n['coverage_order_1based']-1]
    assert r['key']==n['key']=='pet/'+e['key'] and n['id']==e['id']
    assert r['role']==n['role'] and r['role'] in ('candidate','train')
    assert r['image']==e['image'] and r['label']==e['label']
    review[r['key']]=n
assert len(review)==37 and [k for k,n in review.items() if n['hold']]==['pet/e224f21344205091']
train=[r for r in rows if r['key'].startswith('pet/') and r['role'] in ('candidate','train')]
assert len(train)==104 and len({r['image'] for r in train})==104
archive=Path('.codex-tmp/yolo-training/six-dev-650-r2-20261218.zip')
out=local/'review-only.zip'
counts=Counter()
members={}
with ZipFile(archive) as z, ZipFile(out,'w',ZIP_STORED) as dest:
    for r in train:
        key=r['key']
        if review.get(key,{}).get('hold'):
            continue
        counts[r['role']]+=1
        for kind,ext,field in [('images','jpg','image'),('labels','txt','label')]:
            k='pet/train/'+kind+'/'+key.split('/')[1]+'.'+ext
            data=z.read(k)
            assert sha(data)==r[field]
            if field=='label':
                counts['boxes']+=len(data.splitlines())
                counts['empty']+=not data.strip()
            members[k]=r[field]
            dest.writestr(ZipInfo(k),data)
with ZipFile(out) as z:
    assert len(z.namelist())==206 and {k:sha(z.read(k)) for k in z.namelist()}==members
    assert not any('e224f21344205091' in k for k in members)
assert counts['boxes']==110 and counts['empty']==18
print(counts,sha(out.read_bytes()))
