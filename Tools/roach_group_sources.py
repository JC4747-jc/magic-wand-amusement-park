"""Bounded CC0/BY metadata pass for potential indoor groups. Never fetch blind media."""
from interior_bug_sources import (inputs as history,Path,guard,root,sha,tokens,signature,screen,
    require,host,Image,io,json,sys,re,time,subprocess,fingerprints,save,get,fields,urlencode)
dest=root/'bugs-roach-groups-20261219'
out=Path("Reports")/dest.name
queries=[(81769,q) for q in ('two cockroaches','cockroaches together','roach trap','cockroaches night','cockroaches pair','cockroaches wall')]+[(121237,''),(82231,'two'),(81769,'cucarachas'),(81769,'тараканы')]

queries.extend([(81769,q) for q in ('two','several','pair','many','multiple','group','infested','trap')])

def inputs():
    seen,ids,known=history()
    name='bugs-interior-20261219'
    b=(out.parent/name/'binding.json').read_bytes()
    require(sha(b)=='267571dc7ee27acdf75d1c86ec1d9bff626452c88a8faff9ce4d4d551b3e5986',name)
    for r in json.loads(b)['records']:
        seen.update(tokens(r))
        for sub,k in [('', 'sha256'),('frames','frame')]:
            data=(root/name/sub/(r['key']+'.jpg')).read_bytes()
            require(sha(data)==r[k],k)
            known.append(signature(data))
    return seen,ids,known

def query(j):
    tax,q=queries[j]
    return "https://api.inaturalist.org/v2/observations?"+urlencode(dict(
        taxon_id=tax,q=q,quality_grade='research',photo_license='cc0,cc-by',
        per_page=120,fields=fields,**({'search_on':'description'} if j>=10 else {})))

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
    for j in (range(10,len(queries)) if '--description' in sys.argv else range(10)):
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

if __name__=='__main__' and '--search' in sys.argv:search()


