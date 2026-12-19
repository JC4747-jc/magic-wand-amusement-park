"""Sequential development intake. Only write reviewable files after comparison with reserved photos."""
from collect_six_reserve import guard,root,folder,out,tokens,source,aliases,audit,Image,io,require,sha,json,Path,ZipFile,download
from review_tiny_bounds import PAGE,template,url2pathname,urlsplit,digest
from check_spider_pair import signature,pinned
from urllib.parse import urlencode
import time,re,subprocess,sys
from review_context import reserved_sources
dest=root/'tiny-invertebrates-20261219'
queries={'Pholcus phalangioides':7,'Eratigena atrica':4,'Tegenaria domestica':4}
cache=root/'bug-confusers-20261218'
def prior():
    seen,known=reserved_sources()
    ids=set()
    for p in list(Path('TrainingData').glob('bugs*.json'))+list(root.glob('bugs-*/acquisition.json')):
        ids.update(re.findall(rb'(?:inat-photo-|inat-observer-|observations/|photos/)[0-9]+',p.read_bytes()))
    return seen,known,ids

def run(fetch):
    seen,known,ids=prior()
    dest.mkdir(exist_ok=True)
    log=dest/'acquisition.json'
    if fetch:require(not log.exists(),'already frozen')
    used=0
    start=time.monotonic()
    results=[]
    calls=[]
    def get(url,file,limit):
        nonlocal used
        if file.is_file():return file.read_bytes()
        if not fetch:return None
        guard()
        if time.monotonic()-start>150 or used+limit>15000000:return None
        try:
            time.sleep(.75)
            data=download(url,limit)
        except subprocess.SubprocessError as e:
            print(file.name,type(e).__name__,getattr(e,'returncode',None))
            return None
        used+=len(data)
        with file.open('xb') as f:f.write(data)
        return data
    for i,(taxon,target) in enumerate(queries.items()):
        url='https://api.inaturalist.org/v1/observations?'+urlencode(dict(quality_grade='research',photo_license='cc0',per_page=36,order_by='created_at',taxon_name=taxon))
        old=json.loads((cache/'acquisition.json').read_bytes())['queries'][i]
        require(old['url']==url,taxon)
        data=pinned(cache/f'query-{i}.json',old['sha256'])
        if not data:continue
        calls.append(dict(url=url,sha256=sha(data)))
        n=0
        for obs in json.loads(data)['results']:
            if n>=target:break
            if obs['quality_grade']!='research' or obs['taxon']['name']!=taxon:continue
            group='inat-observer-'+str(obs['user']['id'])
            author=obs['user']['login']
            ref='observations/'+str(obs['id'])
            tags=aliases([group,author,'https://www.inaturalist.org/'+ref])
            if not author or tags&seen or ref.encode() in ids or group.encode() in ids:continue
            photos=[x for x in obs['photos'] if x.get('license_code')=='cc0' and x.get('attribution')]
            if not photos:continue
            ph=photos[-1]
            key='inat-photo-'+str(ph['id'])
            u=urlsplit(ph['url'])
            if key.encode() in ids or ('photos/'+str(ph['id'])).encode() in ids:continue
            if u.hostname!='inaturalist-open-data.s3.amazonaws.com' or not re.fullmatch('/photos/'+str(ph['id'])+r'/square\.jpe?g',u.path,re.I):continue
            link='https://'+u.hostname+u.path.replace('/square.','/large.')
            b=get(link,dest/(key+'.jpg'),1300000)
            if not b or 'sha:'+sha(b) in seen:continue
            with Image.open(io.BytesIO(b)) as im:
                if im.format!='JPEG' or max(im.size)>1600 or im.getexif().get(274,1)!=1:continue
                size=list(im.size)
            sig=signature(b)
            dist=min((v^w).bit_count() for old in known for v in sig for w in old)
            if dist<=7:continue
            known.append(sig)
            seen.update(tags)
            results.append(dict(key=key,group=group,author=author,attribution=ph['attribution'],taxon=taxon,license='https://creativecommons.org/publicdomain/zero/1.0/',source_page='https://www.inaturalist.org/'+ref,url=link,sha256=sha(b),size=size,distance=dist))
            print(len(results)-1,key,taxon,flush=True)
            n+=1
        print(taxon,n,used)
    require(results,'no matches')
    payload=json.dumps(dict(queries=calls,records=results,approved=False),indent=2).encode()
    if fetch:
        with log.open('xb') as f:f.write(payload)
    require(log.read_bytes()==payload,'replay')
    print(len(results),sha(payload))
if __name__=='__main__':run('--fetch' in sys.argv)


