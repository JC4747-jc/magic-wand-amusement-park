"""Recheck local candidates against source rows and known images without displaying pixels."""
from open_six_intake import *
from review_plant_edges import PAGE,template,url2pathname,urlsplit
from zipfile import ZipFile

def fingerprint(data,pin):
    require(sha(data)==pin,'image hash')
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        return difference_hash(im)

def verify():
    reserved=set()
    pool={r['id']:(r,t) for r,t in select(reserved)}
    prior=[]
    for x in template(PAGE)[1]['rows']:
        p=Path(url2pathname(urlsplit(x['url']).path))
        prior.append(fingerprint(p.read_bytes(),x['image']))
    with ZipFile(root/'six-active-20261218.zip') as z:
        idx=z.read('index.json')
        require(idx==Path('Reports/six-active-20261218/index.json').read_bytes(),'index')
        for x in json.loads(idx)['records']:
            if x['split']=='test':
                prior.append(fingerprint(z.read(x['image']),x['image_sha256']))
    require(len(prior)==775,'prior')
    guard()
    raw=(out/'intake.json').read_bytes()
    doc=json.loads(raw)
    require(doc['pins']==pins and doc['approved'] is False and len(doc['records'])==25,'queue')
    counts=Counter()
    nearest={}
    for r in doc['records']:
        k=r['id']
        original,t=pool[k]
        require(not reserved&t and all(r[a]==v for a,v in original.items()),k)
        reserved.update(t)
        base=out/('plant' if r['boxes'][0][0]==4 else 'room')
        data=(base/'images'/(k+'.jpg')).read_bytes()
        with Image.open(io.BytesIO(data)) as im:require(list(im.size)==r['size'],k)
        dh=fingerprint(data,r['sha256'])
        nearest[k]=min((dh^h).bit_count() for h in prior)
        prior.append(dh)
        text=(base/'labels'/(k+'.txt')).read_bytes()
        require(sha(text)==r['label_sha256'] and text==label(original),k)
        for line,(c,i,x,X,y,Y) in zip(text.splitlines(),original['boxes'],strict=True):
            j,u,v,w,h=map(float,line.split())
            require(j==c%4 and max(abs(a-b) for a,b in zip([u-w/2,u+w/2,v-h/2,v+h/2],[x,X,y,Y]))<1e-8,k)
            counts[['chair','couch','bed','dining table','Houseplant'][c]]+=1
    report=Path('Reports')/out.name
    report.mkdir(exist_ok=True)
    (report/'intake.json').write_bytes(raw)
    checks=dict(images=len(nearest),boxes=dict(counts),min_dhash=nearest,
                quarantine=[k for k,n in nearest.items() if n<=5],approved=False,sha256=sha(raw))
    (report/'checks.json').write_text(json.dumps(checks,indent=2),'utf8')
    print(counts,min(nearest.values()),checks['quarantine'])
if __name__=='__main__':verify()
