"""Bounded development acquisition from cached Open Images validation metadata."""
from acquire_bug_confusers import prior,signature,pinned,aliases,root,guard,require,Path,json,Image,io,sha,download
from review_bug_extremities import PAGE,template,digest,save,canonical
from review_bug_confusers import CLASSES
from open_six_intake import ids
from collections import defaultdict,Counter
import csv,sys,time,subprocess,re
dest=root/'room-couch-20261219'
out=Path('Reports')/dest.name
pins={'boxes':'d8bbd59410af14835d7733165a7bb8a3f0213981b22dd5077b0b9f7878991ff2',
      'images':'ed93a0e121fe345effdfc7359b848dbc64a1ff6778c8c73563157cb500b33a17'}
def source(kind):
    p=root/'source-metadata'/('openimages-validation-'+kind+'.csv')
    require(digest(p)==pins[kind],kind)
    with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.reader(f)

def coverage():
    require(digest(PAGE)=='d57c8cefa2bd23c58dba389b9844f5e66aad1dbb233d596f6359a663a2793ffe','queue')
    rows=template(PAGE)[1]['rows']
    require(len(rows)==701,'rows')
    summary={}
    for profile,names in CLASSES.items():
        splits={}
        for split in ['train','valid','candidate','held','full','partial']:
            items=[r for r in rows if r['profile']==profile and r['split']==split]
            if not items:continue
            by={}
            for name in names:
                found=[r for r in items if any(c==name for c,b in r['gt'])]
                by[name]=dict(frames=len(found),boxes=sum(c==name for r in found for c,b in r['gt']),
                              sourceStrings=len({r['source'] for r in found}))
            splits[split]=dict(frames=len(items),empty=sum(not r['gt'] for r in items),classes=by)
        summary[profile]=splits
    save(out/'coverage.json',canonical(dict(page=digest(PAGE),profiles=summary)))
    return rows

def pool():
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    boxes=defaultdict(list)
    for i,b in enumerate(source('boxes')):
        k,_,tag,conf=b[:4]
        if tag=='/m/01g317':skip.add(k)
        if tag not in ids[:4]:continue
        if conf!='1' or '1' in b[10:]:skip.add(k)
        boxes[k].append([ids.index(tag),i,*map(float,b[4:8]),*map(int,b[8:10])])
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or subset!='validation' or row[-1]!='0.0':continue
        if not any(b[0]==1 for b in boxes.get(k,[])):continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        yield dict(key=k,author=name,page=page,license=lic,account=account,sourceBoxes=boxes[k],
                   url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')

def collect(fetch):
    rows=coverage()
    seen,known,_=prior()
    for r in rows[686:]:
        seen.update(aliases([r['source']]))
        known.append(signature(pinned(root/'bug-confusers-20261218/frames'/(r['key'].split('/')[1]+'.jpg'),r['image'])))
    require(len(known)==793,'guard scope')
    if fetch:dest.mkdir(exist_ok=False)
    candidates=sorted(pool(),key=lambda r:(not any(b[0]==1 and b[6] for b in r['sourceBoxes']),len(r['sourceBoxes']),r['key']))
    records=[]
    used=attempts=0
    start=time.monotonic()
    for r in candidates:
        k=r['key']
        path=dest/(k+'.jpg')
        tags=aliases(['name:'+r['author'],'flickr:'+r['account'].rstrip('/').split('/')[-1],r['page']])|{'id:'+k}
        if tags&seen:continue
        guard()
        if fetch:
            if attempts>=16 or used>14*2**20 or time.monotonic()-start>100:break
            attempts+=1
            try:data=download(r['url'],2*2**20)
            except subprocess.SubprocessError:continue
            used+=len(data)
        elif path.exists():data=path.read_bytes()
        else:continue
        with Image.open(io.BytesIO(data)) as im:
            if im.format!='JPEG' or max(im.size)>2048 or im.getexif().get(274,1)!=1:continue
            r.update(size=list(im.size))
        sig=signature(data)
        dist=min((v^w).bit_count() for v in sig for group in known for w in group)
        if dist<=7 or 'sha:'+sha(data) in seen:continue
        if fetch:save(path,data)
        seen.update(tags)
        known.append(sig)
        r.update(distance=dist,sha256=sha(data))
        records.append(r)
        if len(records)==10:break
    require(records,'no eligible images')
    doc=canonical(dict(pins=pins,approved=False,records=records))
    if fetch:save(dest/'intake.json',doc)
    require(doc==(dest/'intake.json').read_bytes(),'offline parity')
    print(len(records),used,attempts,sha(doc))
if __name__=='__main__':collect('--fetch' in sys.argv)
