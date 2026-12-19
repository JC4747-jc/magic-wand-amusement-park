"""Sequential development intake. Only write reviewable files after comparison with reserved photos."""
from collect_six_reserve import guard,root,folder,out,tokens,source,aliases,audit,Image,io,require,sha,json,Path,ZipFile,download
from review_tiny_bounds import PAGE,template,url2pathname,urlsplit,digest
from check_spider_pair import signature,pinned
from urllib.parse import urlencode
import time,re,subprocess,sys
dest=root/'bug-confusers-20261218'
queries={'Pholcus phalangioides':5,'Eratigena atrica':3,'Tegenaria domestica':3,
 'Scutigera coleoptrata':3,'Lepisma saccharinum':3,'Anthrenus verbasci':3}
def prior():
    guard()
    seen=set()
    audit(seen)
    known=[]
    require(digest(PAGE)=='a3437eece542b8c6e55a1d0476bab6958585782fdd27ad67e92a15cb60574be9','dev')
    for row in template(PAGE)[1]['rows']:
        p=Path(url2pathname(urlsplit(row['url']).path))
        known.append(signature(pinned(p,row['image'])))
        seen.update(aliases([row['source']]))
    extra={}
    for x in json.loads(pinned(out/'intake.json','1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8'))['records']:
        profile='plant' if x['boxes'][0][0]==4 else 'room'
        seen.update(tokens(dict(x,key=profile+'/'+x['id'])))
        extra[x['sha256']]=out/profile/'images'/(x['id']+'.jpg')
    for x in json.loads(pinned(Path('Reports/six-blind-queue-20261218/reserve.json'),'c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11'))['records']:
        seen.update(tokens(x))
        extra[x['sha256']]=folder/(x['key'].split('/')[1]+'.jpg')
    with ZipFile(root/'six-active-20261218.zip') as z:
        for x in json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),'ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'))['mapping']:
            h=x['hash']
            k,v=x['key'].split('/')
            b=pinned(extra.pop(h),h) if h in extra else z.read(k+'/test/images/'+v+'.jpg')
            require(sha(b)==h,'reserved')
            known.append(signature(b))
    require(len(known)==778 and not extra,'prior')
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
        if time.monotonic()-start>160 or used+limit>24000000:return None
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
        data=get(url,dest/f'query-{i}.json',3000000)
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
            n+=1
        print(taxon,n,used)
    require(results,'no matches')
    payload=json.dumps(dict(queries=calls,records=results,approved=False),indent=2).encode()
    if fetch:
        with log.open('xb') as f:f.write(payload)
    require(log.read_bytes()==payload,'replay')
    print(len(results),sha(payload))
if __name__=='__main__':run('--fetch' in sys.argv)
