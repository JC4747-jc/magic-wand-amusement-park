"""Selective CC0 media only. Keep GBIF raw metadata and photos local."""
from collect_tiny_invertebrates import (root,guard,sha,pinned,Path,require,json,io,Image,signature,
    aliases,download,time,subprocess,re,sys)
from review_legs import reserved_sources as prior
import cv2,numpy as np
cv2.setNumThreads(1)
def reserved_sources():
    seen,known=prior()
    d=root/'germanica-20261219'
    for s in json.loads(pinned(d/'acquisition.json','4840408acfb779656896258f8d38f7dd83a0e6e7ba80b233ff7acbf48366e31e'))['records']:
        seen.update(tags(s))
        known.append(signature(pinned(d/(s['key']+'.jpg'),s['sha256'])))
    require(len(known)==863,'baseline')
    return seen,known
def field(b):
    im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_GRAYSCALE)
    h,w=im.shape
    mask=(im<min(95,np.median(im)*.62)).astype(np.uint8)
    stats=cv2.connectedComponentsWithStats(mask)[2]
    return any(2<=min(a,c)<=.14*max(w,h) and max(a,c)<.27*max(w,h) and area>=10
               and .12*w<x+a/2<.88*w and .12*h<y+c/2<.88*h for x,y,a,c,area in stats[1:]) and mask.mean()<.225

from review_context import save,canonical
dest=root/'americana-20261219'
query='https://api.gbif.org/v1/occurrence/search?scientificName=Periplaneta%20americana&mediaType=StillImage&limit=200&license=CC0_1_0'
pin='5e9813bea04bf6f87ae30d15debd5260dca03cc26d0e9db088f6dd43f70ff673'
license_url='https://creativecommons.org/publicdomain/zero/1.0/'
def tags(r):
    return aliases([r['author'],r['source_page'],r['group'],r['key']])
def collect(fetch, tile=False):
    dest=root/('tile-20261219' if tile else 'americana-20261219')
    guard()
    dest.mkdir(exist_ok=True)
    log=dest/'acquisition.json'
    if fetch:require(not log.exists(),'already frozen')
    data=json.loads(pinned(Path('.codex-tmp/gbif-americana.json'),pin))
    seen,known=reserved_sources()
    if tile:
        folder=root/'americana-20261219'
        for s in json.loads(pinned(folder/'acquisition.json','14be6f183c19820281ee50be6aeee77080750344a302bd938c0cc13e6acbb165'))['records']:
            seen.update(tags(s))
            known.append(signature(pinned(folder/(s['key']+'.jpg'),s['sha256'])))
    ids=set()
    for p in list(Path('TrainingData').glob('bugs*.json'))+list(root.glob('bugs-*/acquisition.json')):
        ids.update(re.findall(rb'(?:inat-photo-|observations/|photos/)[0-9]+',p.read_bytes()))
    records=[]
    start=time.monotonic()
    used=0
    trials=0
    for obs in data['results']:
        guard()
        page=obs['occurrenceID']
        if obs.get('species')!='Periplaneta americana' or not re.fullmatch(r'https://www.inaturalist.org/observations/\d+',page):continue
        if ('observations/'+page.split('/')[-1]).encode() in ids:continue
        for m in obs['media']:
            if m.get('license','').replace('http:','https:')!=license_url or m.get('publisher')!='iNaturalist':continue
            match=re.fullmatch(r'https://inaturalist-open-data.s3.amazonaws.com/photos/(\d+)/original\.jpe?g',m['identifier'],re.I)
            if not match or not m.get('creator') or m['creator']!=m.get('rightsHolder'):continue
            key='inat-photo-'+match[1]
            if tile and key!='inat-photo-609189861':continue
            if key.encode() in ids or ('photos/'+match[1]).encode() in ids:continue
            url=m['identifier'].replace('/original.','/large.')
            r=dict(key=key,author=m['creator'],attribution=m['creator'],license=license_url,
                group='gbif-creator-'+sha(m['creator'].strip().casefold().encode())[:20],
                source_page=page,url=url,taxon=obs['species'],gbif=obs['key'],photo=m['references'])
            if seen&tags(r):continue
            p=dest/(key+'.jpg')
            if not p.exists() and fetch and not tile:
                if trials>=32 or len(records)>=10 or time.monotonic()-start>150:break
                trials+=1
                thumb=dest/(key+'.small.jpg')
                if not thumb.exists():
                    try:
                        b=download(url.replace('/large.','/small.'),140000)
                    except subprocess.SubprocessError:break
                    used+=len(b)
                    save(thumb,b)
                if not field(thumb.read_bytes()):break
            if not p.exists():
                if not fetch or time.monotonic()-start>180 or used+1300000>18000000:break
                try:
                    b=download(url,1300000)
                except subprocess.SubprocessError as e:
                    print(key,getattr(e,'returncode','timeout'))
                    break
                used+=len(b)
                save(p,b)
            b=p.read_bytes()
            with Image.open(io.BytesIO(b)) as im:
                if im.format!='JPEG' or max(im.size)>1600 or im.getexif().get(274,1)!=1:break
                size=list(im.size)
            sig=signature(b)
            distance=min((x^y).bit_count() for x in sig for group in known for y in group)
            if distance<=7:break
            known.append(sig)
            seen.update(tags(r))
            r.update(sha256=sha(b),size=size,distance=distance)
            print(len(records),key,size,distance)
            records.append(r)
            break
    require(records,'no media')
    raw=canonical(dict(approved=False,queries=[dict(url=query,sha256=pin)],records=records))
    if fetch:save(log,raw)
    require(log.read_bytes()==raw,'replay')
    print(sha(raw),used,trials)
if __name__=='__main__':collect('--fetch' in sys.argv,'--tile' in sys.argv)


