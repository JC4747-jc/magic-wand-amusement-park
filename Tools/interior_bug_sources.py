"""Collect bounded metadata first. Only explicitly selected photos are fetched."""
from bug_source_intake import (Path,guard,download,root,boundaries,sha,tokens,signature,
    screen,require,host,Image,io,json,sys,re,time,subprocess,fingerprints)
from urllib.parse import urlencode
from review_spiders import save

dest=root/'bugs-interior-20261219'
out=Path('Reports')/dest.name
queries=[(47823,'mating'),(47823,'pair'),(47823,'two'),(47118,'spiders bathroom'),
         (47118,'spiders ceiling'),(81769,'infestation'),(81769,'kitchen'),
         (81769,'cockroaches trap'),(121237,'apartment'),(82231,'sewer')]
fields='id,description,taxon.id,taxon.name,taxon.ancestor_ids,quality_grade,photos.id,photos.url,photos.attribution,photos.license_code,user.id,user.login'

def inputs():
    seen,ids,known=boundaries()
    for name,pin in [('insect-detail-20261219','2985cbd7f8c86441a50f090cada4057e6fca3a145fd256d891c7d19f67e67022'),
                     ('bugs-multiple-20261219','e8965ba30d66065d7fb2c496c5dbda7ad5b7ceca5b5275e43f13364206736ea2')]:
        b=(out.parent/name/'binding.json').read_bytes()
        require(sha(b)==pin,name)
        for r in json.loads(b)['records']:
            seen.update(tokens(r))
            for sub,k in [('', 'sha256'),('frames','frame')]:
                data=(root/name/sub/(r['key']+'.jpg')).read_bytes()
                require(sha(data)==r[k],k)
                known.append(signature(data))
    for p in root.glob("*/acquisition.json"):
        ids.update(re.findall(rb'(?:inat-photo-|inat-observer-|observations/|photos/)[0-9]+',p.read_bytes()))
    return seen,ids,known

def query(j):
    tax,q=queries[j]
    return "https://api.inaturalist.org/v2/observations?"+urlencode(dict(
        taxon_id=tax,q=q,quality_grade='research',photo_license='cc0,cc-by',
        per_page=60,fields=fields))

def get(path,url,cap,start):
    guard()
    if path.is_file():return path.read_bytes()
    require(time.monotonic()-start<180,'time budget')
    time.sleep(1.1)
    try:b=download(url,cap)
    except subprocess.SubprocessError as e:
        print(path.name,getattr(e,'returncode',None),flush=True)
        return None
    save(path,b)
    return b

def entry(j,i,n,b):
    o=json.loads(b)['results'][i]
    taxon=o['taxon']
    if o['quality_grade']!='research' or queries[j][0] not in taxon['ancestor_ids']+[taxon['id']]:return
    photo=o['photos'][n]
    pid=str(int(photo['id']))
    if not re.fullmatch(re.escape(host+pid)+r'/square\.jpe?g',photo['url'],re.I):return
    if photo['license_code'] not in ('cc0','cc-by') or not photo['attribution']:return
    return dict(key='inat-photo-'+pid,author=o['user']['login'],group='inat-observer-'+str(o['user']['id']),
        page='https://www.inaturalist.org/observations/'+str(o['id']),taxon=taxon['name'],
        attribution=photo['attribution'],license=photo['license_code'],query=sha(b),
        url=photo['url'].replace('/square.','/large.'),selection=[j,i,n])

def search():
    start=time.monotonic()
    seen,ids,_=inputs()
    for j in range(len(queries)):
        b=get(dest/f'q{j}.json',query(j),1400000,start)
        if not b:continue
        data=json.loads(b)
        print(j,data['total_results'],flush=True)
        for i,o in enumerate(data['results']):
            for n in range(len(o['photos'])):
                r=entry(j,i,n,b)
                if not r or not screen(r,seen,ids):continue
                print(j,i,n,len(o['photos']),r['taxon'],' '.join((o.get('description') or '').split())[:150],flush=True)
                break

if __name__=='__main__' and sys.argv[1:]==['--search']:search()
