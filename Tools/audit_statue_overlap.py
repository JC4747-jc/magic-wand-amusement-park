"""Cross-check held photos against the pinned archive. No predictions or split changes."""
from lock_six_test_20261218 import BASE,PIN,LOCK,aliases,check,sha,perceptual,Image,ImageOps,io,Path,ZipFile,json,hashlib
from score_six_boxes import iou
from itertools import combinations


def signature(raw,meta):
    im=Image.open(io.BytesIO(raw)).convert('RGB')
    hashes={sha(raw),sha(im.tobytes()),sha(ImageOps.mirror(im).tobytes())}
    if meta.get('content_rect') and meta.get('camera_sha256')==sha(raw):
        x,y,w,h=meta['content_rect']
        im=im.crop((x,y,x+w,y+h))
    return hashes,(perceptual(im),perceptual(ImageOps.mirror(im)))


def audit(extra=None):
    with BASE.open('rb') as f:
        check(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'active archive')
    lock=sha(LOCK.read_bytes())
    check(lock=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','test lock')
    raw=Path('TrainingData/statue-overlap-20261218.json').read_bytes()
    check(sha(raw)=='e0e1cfb0f1865afdacdaa402d57d20032a0e215d451e6cfd6ad197d9e26d1b39','annotations')
    doc=json.loads(raw)
    catalog=Path(doc['source']).read_bytes()
    check(sha(catalog)==doc['source_sha256'],'provenance')
    held={str(r['id']):r for r in json.loads(catalog)['held']}
    if extra:
        for key,(row,boxes) in extra.items():
            check(key not in doc['instances'],key)
            held[key]=row
            doc['instances'][key]=boxes
    candidates={}
    details={}
    conflicts=[]
    comparisons=0
    def compare(key,tokens,sig):
        nonlocal comparisons
        for k,(prior,ph) in candidates.items():
            if tokens & prior:
                conflicts.append([k,key,'identity or source'])
            if sig:
                comparisons+=1
                distance=min((a^b).bit_count() for a in ph for b in sig)
                details[k]['min_distance']=min(details[k]['min_distance'],distance)
                if distance<=7: conflicts.append([k,key,'similar',distance])
    for key,boxes in doc['instances'].items():
        m=held[key]
        image=Path(m.get('path') or m['image_path']).read_bytes()
        check(sha(image)==m['sha256'] and (m.get('status')=='HOLD_NOT_NEGATIVE' or
              (key.startswith('geo-') and m.get('image_id')==key and m.get('reason'))),key)
        hashes,sig=signature(image,m)
        tokens=aliases({},m)|hashes|{'commons-'+key,key}
        compare(key,tokens,sig)
        candidates[key]=(tokens,sig)
        details[key]=dict(min_distance=64,boxes=len(boxes),image=sha(image),
            max_same_class_iou=max((iou(a[1:],b[1:]) for a,b in combinations(boxes,2) if a[0]==b[0]),default=0))
    batches={}
    with ZipFile(BASE) as z:
        idx=json.loads(z.read('index.json'))
        for row in idx['records']:
            key=row['id']
            meta={}
            if row.get('batch'):
                batch=row['batch']
                if batch not in batches:
                    path,=Path('TrainingData').glob(batch+'-2026121?.json')
                    batches[batch]=json.loads(path.read_bytes())['records']
                found=[m for m in batches[batch] if key in (m.get('key'),m.get('image_id'))]
                if found:meta,=found
                else:
                    check(batch=='plant-near' and key in ('3f26f78e96430d20','133667cd04b760e7'),key)
                    credits=z.read('plant/sources/plant-near-ATTRIBUTION.txt').decode().splitlines()
                    fields=next(s for s in credits if s.startswith(key+' | ')).split(' | ')
                    meta=dict(author=fields[-3],source_page=fields[-2])
            hashes,sig=signature(z.read(row['image']),meta)
            compare(key,hashes|aliases(row,meta)|{key,row.get('source_sha256')},sig)
        for row in idx['legacy_not_exported']:
            compare(row['id'],aliases(row,{})|{row['id'],row['image_sha256']},None)
    n=len(candidates)
    check(comparisons==666*n+n*(n-1)//2 and len(idx['legacy_not_exported'])==94,'coverage')
    return dict(archive=PIN,lock=lock,comparisons=comparisons,legacy_metadata_only=94,
                photos=details,conflicts=conflicts,training_approved=False,independent_review=False)


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))

