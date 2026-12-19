"""Bounded public development intake, without touching validation or training sets."""
from collect_dining_tree import (root,guard,require,tags,signature,save,canonical,download,
    Image,io,sha,Path,json,sys,time,subprocess,defaultdict,re,pinned)
dest=root/'small-context-20261219'
out=Path('Reports')/dest.name

from open_six_intake import source,pins
from review_seat import reserved_sources
classes={'/m/01yrx':'Cat','/m/0bt9lr':'Dog','/m/09kmb':'Spider','/m/07j7r':'Tree'}
def pool():
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    boxes=defaultdict(list)
    for i,b in enumerate(source('boxes')):
        k,_,tag,conf=b[:4]
        if tag not in classes:continue
        if conf!='1' or '1' in b[9:]:skip.add((k,classes[tag] if classes[tag] not in ('Cat','Dog') else 'pet'))
        boxes[k].append([classes[tag],i,*map(float,b[4:8]),*map(int,b[8:10])])
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or subset!='test' or row[-1]!='0.0' or not boxes.get(k):continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        for tag,idx,x,X,y,Y,occ,trunc in boxes[k]:
            group='pet' if tag in ('Dog','Cat') else tag
            if (k,group) in skip or not .018<min(X-x,Y-y)<.078:continue
            if tag=='Tree' and (sum(b[0]==tag for b in boxes[k])>2 or Y-y<.06 or occ):continue
            yield dict(key=k,author=name,page=page,license=lic,account=account,boxes=boxes[k],
                profile=tag,target=idx,url=f'https://open-images-dataset.s3.amazonaws.com/test/{k}.jpg')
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
    for profile in ('Spider','Cat','Dog','Tree'):
        def order(r):
            tag,idx,x,X,y,Y,occ,trunc=next(b for b in r['boxes'] if b[1]==r['target'])
            return (len(r['boxes'])>2,abs(min(X-x,Y-y)-.039),r['key'])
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
                _,_,x,X,y,Y,_,_=next(b for b in r['boxes'] if b[1]==r['target'])
                r.update(short=round(min((X-x)*im.width,(Y-y)*im.height)*640/max(im.size),2))
            sig=signature(data)
            dist=min((v^w).bit_count() for v in sig for group in known for w in group)
            if dist<=7 or 'sha:'+sha(data) in seen:continue
            if fetch:save(path,data)
            seen.update(tags(r))
            known.append(sig)
            r.update(distance=dist,sha256=sha(data))
            records.append(r)
            count+=1
            print(len(records)-1,k,profile,im.size,r["short"],flush=True)
            if count==5:break
    require(records,'no eligible images')
    doc=canonical(dict(pins=pins,approved=False,records=records))
    if fetch:save(log,doc)
    require(doc==log.read_bytes(),'offline parity')
    print(len(records),used,attempts,sha(doc))
if __name__=='__main__':collect('--fetch' in sys.argv)


