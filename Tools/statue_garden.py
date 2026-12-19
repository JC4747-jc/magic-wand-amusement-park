"""Select previously unused Commons photographs for development annotation."""
import sys,html,re,json
from pathlib import Path
from tree_meadow import seen,blind,used,root,tags,identities,fingerprints
from bronze_field import pinned,require,digest,candidates
from sofa_field import collect_batch
folder=root/'statue-garden-20261219'
prior={'tree-meadow-20261219':'971a11394c06df54c568432857ed93052e13fe1efefa7e0c098a1f7d1bc93200',
       'bronze-detail-20261219':'8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a'}
def sources():
    excluded=set(seen)
    skip=set(blind)
    for name,pin in prior.items():
        for r in json.loads(pinned(Path('Reports')/name/'binding.json',pin))['records']:
            excluded.update(tags(r['source']))
            skip.add(r['sha256'])
    found={}
    for s,old,known in candidates():
        if s['category'].startswith('Bronze statues of ') and s['url'].lower().endswith(('.jpg','.jpeg')):
            found[s['id']]=s
            skip.update(known)
    base=root/'statue-places-20261217'
    cats={}
    for p in sorted(base.glob('*.json')):
        if p.stem.startswith(('Marble','Stone','Sandstone','Bronze')):
            for m in json.loads(p.read_bytes())['query']['categorymembers']:
                cats[m['pageid'],m['title']]=p
    cached={p.name for p in root.glob('*/wiki-*.jpg')}
    for p in sorted(base.glob('meta-*.json')):
        for e in json.loads(p.read_bytes())['query']['pages']:
            i=e['pageid']
            cf=cats.get((i,e['title']))
            if not cf or 'imageinfo' not in e or f'wiki-{i}.jpg' in cached:continue
            t=e['imageinfo'][0]
            ext=t['extmetadata']
            lic=ext.get('LicenseUrl',{}).get('value','')
            if not re.fullmatch(r'https://creativecommons.org/(licenses/by(-sa)?/[234]\.0|publicdomain/zero/1\.0)/?',lic):continue
            a=html.unescape(re.sub('<[^>]+>','',ext.get('Artist',{}).get('value',''))).strip()
            u=t.get('thumburl','').split('?')[0]
            if not a or not u.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')) or not u.lower().endswith(('.jpg','.jpeg')):continue
            found[i]=dict(id=i,profile='statue',category=cf.stem,categoryHash=digest(cf),meta=p.as_posix(),
                          metadataHash=digest(p),title=e['title'],author=a,page=t['descriptionurl'],license=lic,url=u)
    return {i:s for i,s in found.items() if not tags(s)&excluded and not fingerprints(identities(tags(s)))&used},excluded,skip

ids=[35617038,12736916,49324995,49622905,188621027,35159801,136580934,8346330,127664292,29173293,52763336,8557413,203314563,146227067]

def acquire(fetch=False):
    pool,excluded,skip=sources()
    local=set()
    for i in ids:
        keys=fingerprints(identities(tags(pool[i])))
        require(not keys&local,i)
        local.update(keys)
    folder.mkdir(exist_ok=True)
    return collect_batch(folder,ids,(pool,excluded,skip),fetch)

if __name__=='__main__':
    print(len(acquire(sys.argv[1:]==['--fetch'])))
