"""Bounded manual thumbnail triage, with identity and license checks before display."""
from collect_americana import (root,guard,sha,pinned,Path,require,json,io,Image,signature,
    aliases,time,subprocess,re,sys,save,canonical,query,pin,license_url,dest as previous)
from review_roach import reserved_sources
import requests
dest=root/'roach-distance-20261219'
session=requests.Session()
def get(path,url,limit,active):
    if path.exists():return path.read_bytes()
    if not active:return None
    guard()
    try:
        if 'api.inaturalist.org' in url:
            b=subprocess.run(['curl.exe','-fsS','--max-time','30','--max-filesize',str(limit),url],
                check=True,capture_output=True,timeout=35).stdout
        else:
            with session.get(url,stream=True,timeout=(5,7),allow_redirects=False) as response:
                if response.status_code!=200:return None
                b=response.raw.read(limit+1)
                require(len(b)<=limit,'size')
                with Image.open(io.BytesIO(b)) as im:
                    require(im.format=='JPEG' and max(im.size)<=1600 and im.getexif().get(274,1)==1,'format')
                    im.verify()
        save(path,b)
        return b
    except (requests.RequestException,subprocess.SubprocessError,OSError) as e:
        print(path.name,type(e).__name__,getattr(e,'returncode',None))
        return None

def candidates():
    rows=json.loads(pinned(Path('.codex-tmp/gbif-americana.json'),pin))['results']
    ids=set()
    for p in list(Path('TrainingData').glob('bugs*.json'))+list(root.glob('bugs-*/acquisition.json')):
        ids.update(re.findall(rb'(?:inat-photo-|observations/|photos/)[0-9]+',p.read_bytes()))
    for obs in rows:
        page=obs['occurrenceID']
        if obs.get('species')!='Periplaneta americana' or not re.fullmatch(r'https://www.inaturalist.org/observations/\d+',page):continue
        if ('observations/'+page.split('/')[-1]).encode() in ids:continue
        for m in obs['media']:
            if m.get('license','').replace('http:','https:')!=license_url or m.get('publisher')!='iNaturalist':continue
            match=re.fullmatch(r'https://inaturalist-open-data.s3.amazonaws.com/photos/(\d+)/original\.jpe?g',m['identifier'],re.I)
            if not match or not m.get('creator') or m['creator']!=m.get('rightsHolder'):continue
            key='inat-photo-'+match[1]
            if (previous/(key+'.small.jpg')).exists():break
            if key.encode() in ids or ('photos/'+match[1]).encode() in ids:continue
            yield dict(key=key,author=m['creator'],license=license_url,source_page=page,
                url=m['identifier'].replace('/original.','/large.'),taxon=obs['species'],gbif=obs['key'])
            break

def tags(r):
    return aliases([r[k] for k in ['key','author','source_page','group','login']])
def collect(active):
    dest.mkdir(exist_ok=True)
    seen,known=reserved_sources()
    pool=list(candidates())
    print('eligible',len(pool))
    rows=[]
    queries=[dict(url=query,sha256=pin)]
    start=time.monotonic()
    for j,stop in [(0,20),(20,80),(80,109)]:
        if active and time.monotonic()-start>210:break
        batch=pool[j:stop]
        ids=','.join(r['source_page'].split('/')[-1] for r in batch)
        if j:
            url='https://api.inaturalist.org/v2/observations?id='+ids+'&per_page=60&fields=id,quality_grade,taxon.name,user.id,user.login,photos.id,photos.license_code'
            raw=get(dest/('compact.json' if j==20 else 'tail.json'),url,600000,active)
        else:
            url='https://api.inaturalist.org/v1/observations/'+ids
            raw=get(dest/'batch-0.json',url,4500000,False)
        if not raw:continue
        queries.append(dict(url=url,sha256=sha(raw)))
        obs={str(o['id']):o for o in json.loads(raw)['results']}
        for r in batch:
            if active and time.monotonic()-start>210:break
            o=obs.get(r['source_page'].split('/')[-1])
            if not o or o['quality_grade']!='research' or o['taxon']['name']!=r['taxon']:continue
            if not any('inat-photo-'+str(p['id'])==r['key'] and p['license_code']=='cc0' for p in o['photos']):continue
            r.update(group='inat-observer-'+str(o['user']['id']),login=o['user']['login'])
            if tags(r)&seen:continue
            data=get(dest/(r['key']+'.small.jpg'),r['url'].replace('/large.','/small.'),150000,active and j==80)
            if not data:continue
            sig=signature(data)
            dist=min((v^w).bit_count() for old in known for v in sig for w in old)
            if dist<=7:continue
            r.update(thumb=sha(data),distance=dist)
            seen.update(tags(r))
            known.append(sig)
            rows.append(r)
            save(dest/f'item-{len(rows):02}.json',canonical(r))
            print(len(rows),r['key'])
    require(rows,'no eligible thumbnails')
    data=canonical(dict(records=rows,queries=queries,approved=False))
    save(dest/'all-screen.json',data)
    print(sha(data))

if __name__=='__main__':collect('--fetch' in sys.argv)

