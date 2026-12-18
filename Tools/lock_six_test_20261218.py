"""Pin and recheck six real-photo test splits, independently of train/val growth."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name]='1'
import hashlib, io, json, re, sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from PIL import Image, ImageOps

BASE=Path('.codex-tmp/yolo-training/six-active-20261218.zip')
PIN='a4b6d1704b3bf7779f08f54641cd4791a825d7e8d57fb42c59e457e44709dd7e'
PARENT='84b71d13a6040667142bf1442d4377af863b3747'
LOCK=Path('Reports/six-test-lock-20261218/test.json')
def check(cond,ctx):
    if not cond:
        raise ValueError(ctx)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def norm(s):
    return ' '.join(s.casefold().replace('_',' ').split())
def aliases(r,meta):
    keys=set(r.get('groups',[]))
    if r.get('source_group'):
        keys.add(r['source_group'])
    for k in ('site_group','observation','page','source_page','photo_page'):
        if meta.get(k):
            keys.add(('page' if k.endswith('page') else k)+':'+str(meta[k]))
    if meta.get('author'):
        keys.add('author-name:'+meta['author'])
    return {norm(k) for k in keys}

DCT=np.cos((np.arange(32)+.5)*np.arange(8)[:,None]*np.pi/32)
def perceptual(im):
    a=np.asarray(im.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype=float)
    coeff=(DCT @ a @ DCT.T).ravel()[1:]
    return int.from_bytes(np.packbits(coeff>np.median(coeff)).tobytes(),'big')

def freeze(z):
    idx=json.loads(z.read('index.json'))
    profiles={'room','plant','bugs','pet','tree','statue'}
    check(set(idx['counts'])==profiles,'profiles')
    rows=idx['records']
    check(len({r['id'] for r in rows})==len(rows),'repeated IDs')
    for field in ('image','label'):
        paths={p for p in z.namelist() if '/'+field+'s/' in p}
        check(len(paths)==len(rows) and paths=={r[field] for r in rows},field)
    check(len(z.namelist())==len(set(z.namelist())),'duplicate zip entries')
    names={p:json.loads(z.read(p+'/data.yaml').split(b'names: ')[1]) for p in sorted(profiles)}
    catalog={}; test=[]; seen={}; signatures=[]; hits=[]
    fingerprints={r['id']:r['image_sha256'] for r in rows}
    def add(key,split,identifier):
        old=seen.setdefault(key,(split,identifier))
        check(old[0]==split or 'test' not in (split,old[0]),(identifier,old,key))
    for r in rows:
        key=r['id']; split=r['split']; profile=r['profile']
        check(split in ('train','valid','test') and profile in profiles,key)
        raw=z.read(r['image']); label=z.read(r['label'])
        check(sha(raw)==r['image_sha256'] and sha(label)==r['label_sha256'],key)
        for field in ('image','label'):
            check(r[field].startswith(f'{profile}/{split}/{field}s/'),key)
        check([names[profile][int(line.split()[0])] for line in label.splitlines()]==r['classes'],key)
        meta={}
        if r.get('batch'):
            batch=r['batch']
            if batch not in catalog:
                files=list(Path('TrainingData').glob(batch+'-2026121?.json'))
                check(len(files)==1,batch)
                path=files[0]
                catalog[batch]=(path.as_posix(),json.loads(path.read_bytes())['records'])
            source,records=catalog[batch]
            matches=[m for m in records if key in (m.get('key'),m.get('image_id'))]
            if matches:
                check(len(matches)==1,key)
                meta=matches[0]
            elif batch=='plant-near' and key in ('3f26f78e96430d20','133667cd04b760e7'):
                credit=z.read('plant/sources/plant-near-ATTRIBUTION.txt').decode().splitlines()
                parts=next(line for line in credit if line.startswith(key+' | ')).split(' | ')
                meta=dict(author=parts[-3],source_page=parts[-2])
            else:
                raise ValueError(('missing provenance',key))
        groups=aliases(r,meta)
        check(groups,key)
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        for token in groups|{key,r['image_sha256'],r.get('source_sha256'),sha(im.tobytes()),sha(ImageOps.mirror(im).tobytes())}:
            if token:
                add(token,split,key)
        if meta.get('content_rect') and meta.get('camera_sha256')==sha(raw):
            x,y,w,h=meta['content_rect']
            im=im.crop((x,y,x+w,y+h))
        signatures.append((key,split,perceptual(im),perceptual(ImageOps.mirror(im))))
        if split=='test':
            check(meta and meta['split']=='test' and meta['label_sha256']==sha(label),key)
            check(meta.get('camera_sha256',meta['sha256'])==sha(raw),key)
            check(meta.get('source_group','author-name:'+norm(meta['author']))==r['source_group'],key)
            page=meta.get('source_page') or meta.get('page')
            check(page.startswith('https://') and meta['author'].strip() and
                  re.fullmatch(r'https://creativecommons.org/(licenses/by(-sa)?/[234]\.[05]|publicdomain/zero/1\.0)/?',meta['license']),key)
            test.append(dict(r,origin=source,author=meta['author'],page=page,license=meta['license'],aliases=sorted(groups)))
    for r in idx['legacy_not_exported']:
        for token in aliases(r,{})|{r['id'],r['image_sha256']}:
            add(token,'excluded',r['id'])
    for a,s,h,m in signatures:
        if s!='test':continue
        for b,t,k,n in signatures:
            if t=='test' and b<=a:continue
            d=min((u^v).bit_count() for u in (h,m) for v in (k,n))
            reviewed=(fingerprints[a],fingerprints[b],d)==(
                '679d1f3467c0d282748d26a8147ad6c3e3dbe03e310a476a75e95f88b0536598',
                'deb808db03f160034baa9e8d8959b18d7a0e9462592982c0311a99907d29c4bb',6)
            if d<=7 and not reviewed:hits.append((a,b,d))
    check(len(test)==90 and len({k for r in test for k in r['classes']})==12,'test population')
    result=dict(source=PARENT,baseline_sha256=PIN,names=names,records=sorted(test,key=lambda x:x['id']),
                boxes=dict(Counter(k for r in test for k in r['classes'])),backgrounds=sum(not r['classes'] for r in test),
                training_approved=False,independently_reviewed=False)
    return (json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode(),hits

if __name__=='__main__':
    if sys.argv[1:]==['--evaluation-plan']:
        # Metadata only. Never run freeze() or open the image archive in this mode.
        from six_evaluation_scope import write_plan
        write_plan()
        sys.exit(0)
    path=Path(sys.argv[1]) if len(sys.argv)>1 else BASE
    with ZipFile(path) as z:
        data,hits=freeze(z)
    print(sha(data),hits)
    check(not hits,'review similarity candidates')
    check(sha(data)=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','frozen test hash')
    if not LOCK.exists():
        with path.open('rb') as f:
            check(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'unverified baseline')
        LOCK.parent.mkdir(exist_ok=True)
        with LOCK.open('xb') as f:f.write(data)
    check(LOCK.read_bytes()==data,'test membership, provenance, classes or hashes changed')

