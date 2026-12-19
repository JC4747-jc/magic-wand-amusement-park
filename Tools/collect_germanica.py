"""Selective CC0 media only. Keep GBIF raw metadata and photos local."""
from collect_tiny_invertebrates import (root,guard,sha,pinned,Path,require,json,io,Image,signature,
    aliases,download,time,subprocess,re,sys)
from review_legs import reserved_sources
from review_context import save,canonical
dest=root/'germanica-20261219'
query='https://api.gbif.org/v1/occurrence/search?scientificName=Blattella%20germanica&mediaType=StillImage&limit=20&license=CC0_1_0'
pin='faceac4f71be87c2a8cb503db9644f6200cd6b2f727f6a9b7ac197c47878f80b'
license_url='https://creativecommons.org/publicdomain/zero/1.0/'
def tags(r):
    return aliases([r['author'],r['source_page'],r['group'],r['key']])
def collect(fetch):
    guard()
    dest.mkdir(exist_ok=True)
    log=dest/'acquisition.json'
    if fetch:require(not log.exists(),'already frozen')
    data=json.loads(pinned(Path('.codex-tmp/gbif-germanica.json'),pin))
    seen,known=reserved_sources()
    ids=set()
    for p in list(Path('TrainingData').glob('bugs*.json'))+list(root.glob('bugs-*/acquisition.json')):
        ids.update(re.findall(rb'(?:inat-photo-|observations/|photos/)[0-9]+',p.read_bytes()))
    records=[]
    start=time.monotonic()
    used=0
    for obs in data['results']:
        guard()
        page=obs['occurrenceID']
        if obs.get('species')!='Blattella germanica' or not re.fullmatch(r'https://www.inaturalist.org/observations/\d+',page):continue
        if ('observations/'+page.split('/')[-1]).encode() in ids:continue
        for m in obs['media']:
            if m.get('license','').replace('http:','https:')!=license_url or m.get('publisher')!='iNaturalist':continue
            match=re.fullmatch(r'https://inaturalist-open-data.s3.amazonaws.com/photos/(\d+)/original\.jpe?g',m['identifier'],re.I)
            if not match or not m.get('creator') or m['creator']!=m.get('rightsHolder'):continue
            key='inat-photo-'+match[1]
            if key.encode() in ids or ('photos/'+match[1]).encode() in ids:continue
            url=m['identifier'].replace('/original.','/large.')
            r=dict(key=key,author=m['creator'],attribution=m['creator'],license=license_url,
                group='gbif-creator-'+sha(m['creator'].strip().casefold().encode())[:20],
                source_page=page,url=url,taxon=obs['species'],gbif=obs['key'],photo=m['references'])
            if seen&tags(r):continue
            p=dest/(key+'.jpg')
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
    print(sha(raw),used)
if __name__=='__main__':collect('--fetch' in sys.argv)
