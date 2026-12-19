from sofa_field import root,Path,json,pinned,require,collect_batch,sys,html,re,digest,sources
from label_tree_detail import quarantine,tags
dest=root/'office-20261219'
ids=[104844844,204321811,70751657,160011846,130370387,50742891,131078835,18635120,97810425,114444894,3464162,153507119]
def pool():
    _,seen,skip=sources()
    found={}
    cf=dest/'Office chairs.json'
    p=dest/'meta-1.json'
    members=json.loads(pinned(cf,'66c46ff15032fc3ea633050d5c29cbba45a73f855aca5ef94b90107b53ecf204'))['query']['categorymembers']
    pages=json.loads(pinned(p,'2b62d26de68ad0ff06253b672e1fc025b90000a3bb197f7e4ec1353e3a1ece26'))['query']['pages']
    for e in pages:
        i=e['pageid']
        require(any(m['pageid']==i and m['title']==e['title'] for m in members),i)
        t=e['imageinfo'][0]
        ext=t['extmetadata']
        l=ext.get('LicenseUrl',{}).get('value','')
        if not re.fullmatch(r'https://creativecommons.org/(licenses/by(-sa)?/[234]\.0|publicdomain/zero/1\.0)/?',l):continue
        a=html.unescape(re.sub('<[^>]+>','',ext.get('Artist',{}).get('value',''))).strip()
        u=t.get('thumburl','').split('?')[0]
        if not a or not u.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')) or not u.lower().endswith(('.jpg','.jpeg')):continue
        found[i]=dict(id=i,profile='room',category=cf.stem,categoryHash=digest(cf),meta=p.as_posix(),metadataHash=digest(p),title=e['title'],author=a,page=t['descriptionurl'],license=l,url=u)
    registered,blind=quarantine()
    seen.update(registered)
    for name,h in [('sofa-detail-20261219','0111c87817cae4ae165dd39e9ada6adaf22e64eb018888ada57dccf402d0fb5f'),
                   ('sofa-field-20261219','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'),
                   ('chair-back-20261219','bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669'),
                   ('dining-perspective-20261219','3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9'),
                   ('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'),
                   ('bronze-detail-20261219','8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a')]:
        for r in json.loads(pinned(Path('Reports')/name/'binding.json',h))['records']:
            seen.update(tags(r['source']))
    return found,seen,skip|blind

def collect(fetch=False):
    found,seen,skip=pool()
    for i in ids:
        keys=tags(found[i])
        require(not keys&seen,i)
        seen.update(keys)
    return collect_batch(dest,ids,(found,seen,skip),fetch)

if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
