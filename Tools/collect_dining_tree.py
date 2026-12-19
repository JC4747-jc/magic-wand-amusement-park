"""Sequential development-only selection from cached Open Images validation metadata."""
from collect_room_couch import (root,coverage,prior,aliases,signature,pinned,guard,require,source,ids,
    dest as couch,pins,save,canonical,download,Image,io,sha,Path,json,sys,time,subprocess,defaultdict,re)
dest=root/'dining-tree-20261219'
out=Path('Reports')/dest.name
tree='/m/07j7r'
def tags(r):
    return aliases(['name:'+r['author'],'flickr:'+r['account'].rstrip('/').split('/')[-1],r['page']])|{'id:'+r['key']}
def baseline():
    rows=coverage()
    seen,known,_=prior()
    for r in rows[686:]:
        seen.update(aliases([r['source']]))
        known.append(signature(pinned(root/'bug-confusers-20261218/frames'/(r['key'].split('/')[1]+'.jpg'),r['image'])))
    for r in json.loads(pinned(couch/'intake.json','7da00298592a4312d4144d8427f8de63ff92b51c242c5c265ded6cebd03f9baa'))['records']:
        seen.update(tags(r))
        known.append(signature(pinned(couch/(r['key']+'.jpg'),r['sha256'])))
    require(len(known)==803,'comparison')
    return seen,known

def pool():
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    boxes=defaultdict(list)
    for i,b in enumerate(source('boxes')):
        k,_,tag,conf=b[:4]
        if tag in ('/m/01g317','/m/026qbn5','/m/03m3pdh'):skip.add(k)
        if tag not in (tree,ids[3]):continue
        if conf!='1' or '1' in b[10:]:skip.add(k)
        boxes[k].append([tag,i,*map(float,b[4:8]),*map(int,b[8:10])])
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or subset!='validation' or row[-1]!='0.0' or not boxes.get(k):continue
        b=max(boxes[k],key=lambda v:(v[3]-v[2])*(v[5]-v[4]))
        tag,_,x,X,y,Y,occ,trunc=b
        if tag==tree and (trunc or min(x,y,1-X,1-Y)<.005 or Y-y<.25 or X-x<.12 or len(boxes[k])>4):continue
        if tag!=tree and (X-x<.21 or Y-y<.15):continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        yield dict(key=k,author=name,page=page,license=lic,account=account,sourceBox=b,
                   profile='tree' if tag==tree else 'room',
                   url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')
def collect(fetch):
    seen,known=baseline()
    cache=json.loads(pinned(dest/'combined.json','034cb9390856bbfa0c181ed2586283b1e25876078315b2fabd24f8f0baa28df5'))
    cached={r['key']:r['sha256'] for r in cache['records']}
    log=dest/'screen.json'
    if fetch:require(not log.exists(),'frozen')
    records=[]
    used=attempts=0
    start=time.monotonic()
    candidates=list(pool())
    for profile in ['room','tree']:
        items=[r for r in candidates if r['profile']==profile]
        print(profile,len(items))
        def order(r):
            _,_,x,X,y,Y,occ,trunc=r['sourceBox']
            return (r['key'] not in cached,trunc,abs((Y-y)*(X-x)-.35),r['key'])
        count=0
        for r in sorted(items,key=order):
            k=r['key']
            path=dest/(k+'.jpg')
            if tags(r)&seen:continue
            guard()
            if k in cached:data=pinned(path,cached[k])
            elif fetch:
                if attempts>=24 or used>18*2**20 or time.monotonic()-start>150:break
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
            seen.update(tags(r))
            known.append(sig)
            r.update(distance=dist,sha256=sha(data))
            records.append(r)
            count+=1
            if count==(7 if profile=='room' else 12):break
    require(set(cached)<={r['key'] for r in records},'prior selection')
    require(records,'no eligible images')
    doc=canonical(dict(pins=pins,approved=False,records=records))
    if fetch:save(log,doc)
    require(doc==log.read_bytes(),'offline parity')
    print(len(records),used,attempts,sha(doc))
if __name__=='__main__':collect('--fetch' in sys.argv)
