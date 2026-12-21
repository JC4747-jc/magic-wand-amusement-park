from tree_meadow import seen,blind,used,identities,fingerprints,tags,selected,pool
from sofa_field import root,sha,pinned,collect_batch
from indoor_mix import history,prior,read,identities as accounts
from pathlib import Path
import html,json,re,sys
folder=root/'tree-saplings-20261221'
for num in selected:seen.update(tags(pool[num]))
def sources():
    found={}
    for name,pin in [('grass-title','873c9d37bd0d7290b4b5a75a68bd29dc832088401c15c1fbc5207bedf4adfda5'),('pine','f589b8a8bc1ba1f31443a0d8fd256bf968f9990cf034a63f63fafb9a5a7ef70e'),('saplings','003e2af0485733c7e092ab8ad4469f6bce253c4751db8f73ebe23b315757b43f'),('web','7577623ff828bd04b9fb035188a618b06abdb7a76054020977e08b96ef63a85c')]:
        file=folder/('meta-'+name+'.json')
        pinned(file,pin)
        for e in json.loads(file.read_bytes())['query']['pages']:
            if not e.get('imageinfo'):continue
            i=e['pageid']
            t=e['imageinfo'][0]
            ext=t['extmetadata']
            l=ext.get('LicenseUrl',{}).get('value','')
            if not re.fullmatch(r'https://creativecommons.org/(licenses/by(-sa)?/[234]\.0|publicdomain/zero/1\.0)/?',l):continue
            a=html.unescape(re.sub('<[^>]+>','',ext.get('Artist',{}).get('value',''))).strip()
            u=t.get('thumburl','').split('?')[0]
            if not a or not u.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')) or not u.lower().endswith(('.jpg','.jpeg')):continue
            s=dict(id=i,profile='tree',meta=file.as_posix(),metadataHash=sha(file.read_bytes()),title=e['title'],author=a,page=t['descriptionurl'],license=l,url=u)
            if tags(s)&seen or fingerprints(identities(tags(s)))&used:continue
            found.setdefault(i,s)
    return found

ids=[31628533,195588752,126026278,122982864,9719748,180772202,114988800,124717950,203400277,10746033,7439457,9329302,12287197,32913617,90136991,111222047]
def acquire(fetch=False):
    candidates=sources()
    known,skip=history()
    old=list(read({}).values())
    for b,h in {**prior,'indoor-mix':'fa3142235798b74e06c034bc0774fa865af550a1c7fcdd45729354d3ce5d1703'}.items():
        old.extend(json.loads(pinned(Path('Reports')/(b+'-20261219')/'binding.json',h))['records'])
    for r in old:
        s=r['source']
        known.update(accounts(s) if 'account' in s else tags(s))
        skip.add(r['sha256'])
    blocked=used|fingerprints(identities(known))
    local=set()
    for i in ids:
        s=tags(candidates[i])
        keys=fingerprints(identities(s))
        assert not s&local and not keys&blocked,i
        blocked.update(keys)
        local.update(s)
    return collect_batch(folder,ids,(candidates,seen|known,blind|skip),fetch)
if __name__=='__main__':print(len(acquire(sys.argv[1:]==['--fetch'])))
