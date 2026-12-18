"""Metadata-only cross-profile source audit. No evaluation image access."""
from review_plant_edges import PAGE,template,save,canonical,digest,require,Path,json
from collections import Counter,defaultdict
from urllib.parse import unquote
import re,unicodedata

OUT=Path('Reports/review-sources-20261218')
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',unquote(s).casefold()) if c.isalnum())

def aliases(parts):
    out=set()
    for item in parts:
        if not item:continue
        for p in item.split(' | '):
            p=unquote(p).strip().casefold().split(' · commons ')[0]
            if not p:continue
            if re.fullmatch('[a-f0-9]{64}',p):
                out.add('sha:'+p)
                continue
            out.add('group:'+p)
            prefix,sep,v=p.partition(':')
            if sep and prefix in ('page','https','http'):
                out.add('page:'+norm(p.removeprefix('page:').split('?')[0]))
            elif sep and prefix not in ('author-name','name','flickr','flickr-author','commons','user','creator'):
                continue
            else:
                who=re.split(r' from | at (?:\w+ )?wikipedia',v if sep else p)[0].removeprefix('user:')
                if norm(who):out.add('name:'+norm(who))
    return out

def audit(reserved=None):
    pins={}
    def read(p,pin=None):
        p=Path(p)
        h=digest(p)
        require(not pin or h==pin,p)
        pins[p.as_posix()]=h
        return json.loads(p.read_bytes())
    prior=read('Reports/six-r2-groups-20261218/check.json','1a56d23e25893ae60306dc62742da7fbee2dbc5b74f87a929172bbdf64200366')
    require(not prior['group_hits'] and prior['comparisons']==53184,'previous scope')
    sources={k:read(k,v) for k,v in prior['pins'].items() if k.endswith('.json')}
    idx=sources['Reports/six-active-20261218/index.json']
    lock=sources['Reports/six-test-lock-20261218/test.json']['records']
    seen=read('Reports/plant-dense-20261218/screen.json','d142a1f7f569d78cdf1383eb92d2cd743f65e6a7f37ed4f61312738baca68d65')
    viewed={t['sha256'] for t in seen['excluded_test']}
    pins[PAGE.name]=digest(PAGE)
    require(pins[PAGE.name]=='1cd09bd532988db7936ade114e0d29d8e2b9b92a398459f7884fd0f8aad8b7d8','review')
    rows=template(PAGE)[1]['rows']
    meta={}
    for k,m in sources.items():
        if k.startswith('TrainingData/'):
            for x in m['records']:
                if x.get('sha256'):meta[x['sha256']]=x
    for k in ['room-bunks','room-twins','overlap-stress']:
        for x in read('TrainingData/'+k+'-20261218.json')['records']:meta[x['sha256']]=x
    for x in read('Reports/room-dense-20261218/labels.json')['records']:meta[x['sha256']]=x
    for x in read('Reports/review-plant-edges-20261218/binding.json','c303b2626a6fbc90dfc7c0d9f027a4d7b30d8fbaf6be716a13d0ade11487b75b')['records']:
        meta[x['source']['sha256']]=x['source']
    negatives=read('TrainingData/bugs-pet-training-negative-candidates-20261122.json','4753b153d5b72eda46b9f45a1aebb6e4b3f6ee07969be8ea18f3b653d94ef011')
    neg={x['key']:x for x in negatives['rows']}
    active={r['image_sha256']:r for r in idx['records'] if r['split']!='test'}
    groups=defaultdict(set)
    records={}
    def add(key,role,r,m,parts,hashes):
        require(key not in records,key)
        parts+=list(r.get('groups',[]))+list(r.get('aliases',[]))
        for doc in [r,m]:
            parts.extend(doc.get(k) for k in ('author_name','author','source_group','source_page','photo_page','page','site_group') if isinstance(doc.get(k),str))
        ids=aliases(parts)
        ids.update('sha:'+h for h in hashes if h)
        if r.get('id'):ids.add('id:'+str(r['id']))
        if 'commons.wikimedia.org' in m.get('source_page',''):ids.add('id:commons-'+str(m['id']))
        require(any(z.startswith('group:') for z in ids),key)
        records[key]=role
        for z in ids:groups[z].add(key)
    for x in rows:
        h=x['image']
        r=active.get(h,{})
        require(r or h in meta,x['key'])
        if r:require(r['split']==x['role'] and r['profile']==x['profile'],x['key'])
        parts=[x['source']]
        hashes=[h,r.get('source_sha256')]
        if x['key'].startswith('bugs/petneg-'):
            n=neg.pop(r['id'])
            require(n['author_group']==x['source'] and n['author_group'] in r['groups'],r['id'])
            c=n['credit']
            parts.extend(['name:'+c['Author'],'flickr:'+c['AuthorProfileURL'].rstrip('/').split('/')[-1],c['OriginalLandingURL']])
            hashes.append(n['source_sha256'])
        add(x['key'],x['role'],r,meta.get(h,{}),parts,hashes)
    require(not neg,'unmatched negative credits')
    exposed={}
    for side,items in [('test',lock),('legacy',idx['legacy_not_exported'])]:
        for r in items:
            key=r['profile']+'/'+r['id']
            hashes=[r.get('image_sha256'),r.get('source_sha256')]
            add(key,side,r,{},[],hashes)
            if side=='test' and viewed.intersection(hashes):
                exposed[key]=sorted(viewed.intersection(hashes))
    require(len(exposed)==len(viewed)==26 and len(records)==869,'inventory')
    if reserved is not None:
        reserved.update(groups)
    pairs=defaultdict(list)
    for token,keys in groups.items():
        for i,x in enumerate(sorted(keys)):
            for y in sorted(keys)[i+1:]:
                if records[x]!=records[y]:pairs[x,y].append(token)
    hits=[dict(keys=[x,y],roles=[records[x],records[y]],evidence=sorted(ts)) for (x,y),ts in sorted(pairs.items())]
    hold=set(exposed)
    for pair in hits:
        if 'test' in pair['roles']:
            hold.update(k for k in pair['keys'] if records[k]=='test')
    result=dict(pins=pins,counts=dict(Counter(records.values())),conflicts=hits,
                exposed=sorted(exposed),exclude_from_blind=sorted(hold),
                unverified_remainder=sorted(k for k in records if records[k]=='test' and k not in hold),
                excluded_by_profile=dict(Counter(k.split('/')[0] for k in hold)),
                blind_approved=False,training_approved=False)
    return result
if __name__=='__main__':
    result=audit()
    print(result['counts'],len(result['conflicts']),result['excluded_by_profile'])
    for h in result['conflicts'][:14]:print(ascii(h)[:190])
    save(OUT/'audit.json',canonical(result))
