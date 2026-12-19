"""Separate source pool for densely seated scenes. No test or blind pixels."""
import edge_chair
from indoor_mix import history,prior as earlier,identities,tags,pinned,require,read,used,fingerprints,normalize,Path,json,root
from sofa_field import download,guard,sha,save,Image,BytesIO,time,sys,requests
folder=root/'seat-rows-20261219'
prior=dict(earlier,**{'indoor-mix':'fa3142235798b74e06c034bc0774fa865af550a1c7fcdd45729354d3ce5d1703'})
ids=["f3de8eb609cd1018","5c24a157dc99ac6b","a86c99772420c77e","56e803d5e8c580e0","582cb18866f78e79","f0ec9c4728c00172"]

def acquire(fetch=False):
    seen,skip=history()
    old=list(read({}).values())
    for b,h in prior.items():
        old.extend(json.loads(pinned(Path('Reports')/(b+'-20261219')/'binding.json',h))['records'])
    for r in old:
        s=r['source']
        seen.update(identities(s) if 'account' in s else tags(s))
        skip.add(r['sha256'])
    blocked=used|fingerprints(normalize(seen))
    original=edge_chair.dest
    try:
        edge_chair.dest=folder
        pool={t['id']:t for t in edge_chair.candidates() if t['id'] in ids}
    finally:
        edge_chair.dest=original
    rows=[]
    folder.mkdir(exist_ok=True)
    for i in ids:
        guard()
        t=pool[i]
        keys=fingerprints(normalize(identities(t)))
        require(not keys&blocked and 4<=sum(b[0]==0 for b in t['boxes'])<=20,i)
        blocked.update(keys)
        f=folder/(i+'.jpg')
        if f.exists():raw=f.read_bytes()
        elif fetch:
            time.sleep(1)
            try:raw=download(t['url'],2097152)
            except (requests.RequestException,ValueError) as e:
                print(i,str(e)[:90])
                if getattr(getattr(e,'response',None),'status_code',None)==429:break
                continue
        else:continue
        require(sha(raw) not in skip and len(raw)<=2097152,i)
        skip.add(sha(raw))
        with Image.open(BytesIO(raw)) as im:
            require(im.format=='JPEG' and max(im.size)<=2048 and im.getexif().get(274,1)==1,i)
            im.load()
            save(f,raw)
            rows.append(dict(source=t,sha256=sha(raw),size=list(im.size),bytes=len(raw)))
            if fetch:print(i,im.size,len(raw))
    return rows

if __name__=='__main__':acquire(sys.argv[1:]==['--fetch'])
