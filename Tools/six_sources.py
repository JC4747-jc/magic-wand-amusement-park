"""Verify local attribution records against the exact six-profile annotation inputs."""
from six_inventory import (pinned,require,sha,template,PAGE,Path,guard_split,guard,
    canonical,json,BytesIO,ZipFile,ZipInfo,Counter,save,url2pathname,urlsplit,verify,CLASSES)
import re

out=Path('Reports/six-sources-20261219')
pins={
    'Reports/six-split-20261219/proposal.json':'4ad1113b737afac1c02d3428a303b4185651731f112b7820f6228d7e31e51775',
    'Reports/six-split-20261219/candidate-labels.zip':'bbcf9da20602d7576565e52dff6ea18dff98604488f317bb3722791ac2ac91b2',
    'Reports/review-distance-20261219/groups.json':'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f',
    'Reports/bug-extremities-20261219/audit.json':'560687f70626ae9ce8f124d9bce61a3435a1eab82ebb1bd59fbd4ff327ed99bd',
    'Reports/bug-extremities-20261219/inat-photo-728420970.candidate.txt':'dd2693ff2870c9a602ef5e493b6e4b6ded58cf154134ada1a1f519af4676b988',
    'TrainingData/room-bunks-20261218.json':'9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0',
    'Reports/review-plant-edges-20261218/binding.json':'c303b2626a6fbc90dfc7c0d9f027a4d7b30d8fbaf6be716a13d0ade11487b75b',
    '.codex-tmp/yolo-training/occluded-seat-20261219/screen.json':'ac99b85e9df60a981fb88e756e592be981dbbe8c51a2b6000d31c8a339238d25',
    'Reports/dining-tree-20261219/binding.json':'0f84191f2e6a458249b0bd5c405e9cb29f2a386f3f7077023915ad6f187286bf',
    'Reports/roach-field-20261219/binding.json':'3eb5e71b2684c18f14b9821c6baea473b10671ce71a27d4ba6e862734c35a744',
    'Reports/roach-distance-20261219/binding.json':'740d128d8b535a68fd252e8eabf43408b1a17d4d6bff638659f1946f3214c7b6',
    'Reports/tiny-invertebrates-20261219/binding.json':'e4b1fd45ddcc9f68242fe3b35177d663a80fc914e35c9207a39f886763c2a5ce',
    'Reports/small-context-20261219/binding.json':'63404e184aa599916fb5f1c20aaa6847e436da622526ce69b69b21c80d810ca6',
    'Reports/room-couch-20261219/binding.json':'759b5628fcb47947ec06639de7b48c503fe5a7e98bace3b397539ca7131559c0',
    'Reports/occluded-seat-20261219/binding.json':'f9106062256a48c21c205ab2d1c436b63ae2731cf415aa407ba2c79673aced29',
    'Reports/bug-confusers-20261219/binding.json':'6d7ad7711603db43d6dfbdeeb68e710a652ebaae7ea660ac9401da0ca890b093',
}
holds={'room/8b1cc95385a22519':'product composite with inset',
       'room/927e3a1efe86960a':'activity tables not confirmed dining'}
def load(p):
    return json.loads(pinned(Path(p),pins[p]))

def lookup(wanted):
    sources={}
    def add(h,s,path,status):
        if h in wanted:
            require(h not in sources,h)
            sources[h]=(s,path,status)
    screen=load('.codex-tmp/yolo-training/occluded-seat-20261219/screen.json')
    for path in pins:
        if not path.endswith('binding.json'):continue
        for t in load(path)['records']:
            if 'plant-edges' in path:
                if t['scope']=='edge':add(t['source']['sha256'],t['source'],path,'edge')
                continue
            h=t.get('frame',t.get('image'))
            if h not in wanted:continue
            if 'occluded-seat' in path:
                s,=[q for q in screen['records'] if q['sha256']==h and q['key']==t['key']]
            else:s=t.get('source',t)
            add(h,s,path,t.get('status',t.get('role')))
    path='TrainingData/room-bunks-20261218.json'
    for s in load(path)['records']:
        pinned(Path(s['meta']),s['meta_sha256'])
        add(s['sha256'],s,path,'added')
    require(set(sources)==wanted,'source coverage')
    return sources

def check(r,s,path,status):
    k=r['key']
    page=s.get('page') or s.get('source_page') or s.get('photo')
    require(s['author'].strip() and all(u.startswith('https://') for u in [page,s['url']]),k)
    require(re.fullmatch(r'https://creativecommons\.org/(publicdomain/zero/1\.0|licenses/by(-sa)?/[234]\.0(/de/deed\.en)?)/?',s['license']),k)
    def local(field):return Path(url2pathname(urlsplit(r[field]).path))
    pinned(local('url'),r['image'])
    if 'frame' in s:
        pinned(local('original'),s['sha256'])
        require(r['image']==s['frame'] and r['size']==[640,480],k)
        x,y,z,b=s['content']
        require(all(x<=l<m<=z and y<=t<n<=b for _,(l,t,m,n) in r['gt']),k)
    else:require(s['sha256']==r['image'],k)
    if status=='hold':
        audit=load('Reports/bug-extremities-20261219/audit.json')
        a,=[v for v in audit['checks'] if v['key']==k and v['action']=='candidate']
        f='Reports/bug-extremities-20261219/inat-photo-728420970.candidate.txt'
        require((a['frame'],a['original'],a['projected'])==(r['image'],s['sha256'],r['gt'][0][1]),k)
        require(audit['candidateLabel']==pins[f]==r['annotation'],k)
        verify(pinned(Path(f),pins[f]),r)
        status='candidate after extremity check'
    oi=urlsplit(s['url']).path.split('/')[1] if 'open-images-dataset.' in s['url'] else None
    return dict(key=k,sourceFile=path,sourceStatus=status,image=r['image'],original=s['sha256'],
        author=s['author'],license=s['license'],page=page,url=s['url'],openImagesSplit=oi,
        title=s.get('title'),attribution=s.get('attribution'),content=s.get('content'),
        decision=holds.get(k,'development proposal'),note=r.get('prompt',s.get('note')))

def build():
    guard()
    doc=load('Reports/review-distance-20261219/groups.json')
    pinned(PAGE,doc['page'])
    rows={r['key']:r for r in template(PAGE)[1]['rows']}
    p=load('Reports/six-split-20261219/proposal.json')
    records=p['records']
    new=[t for t in records if t['reason']=='new proposal']
    wants={t['image'] for t in new}
    require(len(new)==84 and len(wants)==81 and set(holds)<={t['key'] for t in new},'selection')
    sources=lookup(wants)
    audit=[]
    for i,t in enumerate(new):
        if i%15==0:guard()
        r=rows[t['key']]
        require(t['image']==r['image'] and t['side']=='train',r['key'])
        audit.append(check(r,*sources[t['image']]))
    archive='Reports/six-split-20261219/candidate-labels.zip'
    buf=BytesIO()
    with ZipFile(BytesIO(pinned(Path(archive),pins[archive]))) as z,ZipFile(buf,'w') as w:
        for t in records:
            if not t['member']:continue
            k=t['key']
            raw=z.read(t['member'])
            require(sha(raw)==t['label'],k)
            verify(raw,rows[k])
            if k in holds:
                t.update(side='excluded',member=None,reason=holds[k])
            else:w.writestr(ZipInfo(t['member']),raw)
    guard_split(doc,{t['key']:t['side'] for t in records})
    with ZipFile(BytesIO(buf.getvalue())) as z:
        require(not z.testzip() and len(set(z.namelist()))==len(z.namelist())==730,'label count')
        for side in ['train','valid']:
            q=[t for t in records if t['side']==side]
            require(all(sha(z.read(t['member']))==t['label'] for t in q),'readback')
            require({(t['key'].split('/')[0],int(l.split()[0])) for t in q for l in z.read(t['member']).splitlines()}
                    =={(k,i) for k,c in CLASSES.items() for i in range(len(c))},side)
    counts=Counter(t['side'] for t in records)
    checkdoc=dict(approved=False,inputs=pins,labels=sha(buf.getvalue()),counts=counts,
        boxes={s:sum(t['boxes'] for t in records if t['side']==s) for s in counts},
        licenses=Counter(s['license'] for s,_,_ in sources.values()),
        openImages=Counter(a['openImagesSplit'] for a in {x['image']:x for x in audit}.values() if a['openImagesSplit']))
    print(counts,checkdoc['boxes'],checkdoc['openImages'])
    for name,data in [('sources.json',canonical(audit)),('checks.json',canonical(checkdoc)),
                      ('proposal.json',canonical(p)),('candidate-labels.zip',buf.getvalue())]:
        save(out/name,data)
if __name__=='__main__':build()
