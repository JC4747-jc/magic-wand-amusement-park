"""Bounded public development intake, without touching validation or training sets."""
from collect_dining_tree import (root,guard,require,source,ids,tags,signature,save,canonical,download,
    Image,io,sha,Path,json,sys,time,subprocess,defaultdict,re,pins,pinned)
from review_linked import reserved_sources
dest=root/'occluded-seat-20261219'
out=Path('Reports')/dest.name

def pool():
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    boxes=defaultdict(list)
    for i,b in enumerate(source('boxes')):
        k,_,tag,conf=b[:4]
        if tag in ('/m/01g317','/m/026qbn5','/m/03m3pdh'):skip.add(k)
        if tag not in ids:continue
        if conf!='1' or '1' in b[10:]:skip.add(k)
        boxes[k].append([ids.index(tag),i,*map(float,b[4:8]),*map(int,b[8:10])])
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or subset!='validation' or row[-1]!='0.0' or not boxes.get(k):continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        for tag,idx,x,X,y,Y,occ,trunc in boxes[k]:
            if (tag==0 and occ and not trunc or tag==4 and trunc) and X-x>.055 and Y-y>.065:
                yield dict(key=k,author=name,page=page,license=lic,account=account,boxes=boxes[k],
                    profile='room' if tag==0 else 'plant',target=idx,
                    url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')
                break

def collect(fetch):
    guard()
    seen,known=reserved_sources()
    log=dest/'screen.json'
    if fetch:require(not log.exists(),'frozen')
    records=[]
    used=attempts=0
    start=time.monotonic()
    items=list(pool())
    for profile in ('room','plant'):
        def order(r):
            tag,idx,x,X,y,Y,occ,trunc=next(b for b in r['boxes'] if b[1]==r['target'])
            return (len(r['boxes'])>6,abs((X-x)*(Y-y)-(.05 if tag==0 else .4)),r['key'])
        count=0
        for r in sorted(items,key=order):
            k=r['key']
            path=dest/(k+'.jpg')
            if r['profile']!=profile or tags(r)&seen:continue
            guard()
            if path.exists():data=path.read_bytes()
            elif fetch:
                if attempts>=26 or used>18*2**20 or time.monotonic()-start>150:break
                attempts+=1
                try:data=download(r['url'],2*2**20)
                except subprocess.SubprocessError:continue
                used+=len(data)
            else:continue
            with Image.open(io.BytesIO(data)) as im:
                if im.format!='JPEG' or max(im.size)>2048 or im.getexif().get(274,1)!=1:continue
                r.update(size=list(im.size))
            sig=signature(data)
            dist=min((v^w).bit_count() for v in sig for group in known for w in group)
            if dist<=7 or 'sha:'+sha(data) in seen:continue
            if fetch:save(path,data)
            seen.update(tags(r))
            known.append(sig)
            r.update(distance=dist,sha256=sha(data))
            records.append(r)
            count+=1
            print(len(records)-1,k,profile,im.size,flush=True)
            if count==7:break
    require(records,'no eligible images')
    doc=canonical(dict(pins=pins,approved=False,records=records))
    if fetch:save(log,doc)
    require(doc==log.read_bytes(),'offline parity')
    print(len(records),used,attempts,sha(doc))
if __name__=='__main__':collect('--fetch' in sys.argv)
