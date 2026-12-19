"""Extend the pinned review without mutating old prompts or decisions."""
from review_seat import (ROOT,PAGE as BASE,OUT as PRIOR,reserved_sources as prior,tags,guard,
    signature,pinned,lock,template,require,digest,canonical,sha,save,intake,Path,json,sys,CLASSES,parse,ZipFile)
from collect_small_context import dest,out
PAGE=ROOT/'six-review-context-728.html'
OUT=Path('Reports/review-context-20261219')
screen='5fd40b280ee15b571a088df41629ddc00c526e134c184e4a0c65f49456a25cdd'
from audit_review_sources import aliases
from collections import defaultdict

def components(rows):
    parent={r['key']:r['key'] for r in rows}
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    first={}
    for r in rows:
        key=r['key']
        for alias in aliases([r['source']])|{'sha:'+r['image']}:
            parent[root(key)]=root(first.setdefault(alias,key))
    result=defaultdict(list)
    for k in sorted(parent):result[root(k)].append(k)
    return sorted(result.values())

def guard_split(doc,assignment):
    # Check the complete map, including cross-profile author and shared-photo links.
    require(set(assignment)==set(doc['splits']),'membership')
    require(all(v in ('train','valid','excluded') or v==doc['splits'][k]
                for k,v in assignment.items()),'split')
    for group in doc['components']:
        sides={assignment[k] for k in group}
        require(not {'train','valid'}<=sides,group)
        if any(k in doc['trainRoles'] for k in group):
            require('valid' not in sides,'training source')
    lock(doc['groups'],{k:assignment[k] for k in doc['assignment']})
    return True

def reserved_sources():
    seen,known=prior()
    for r in json.loads(pinned(dest/'screen.json',screen))['records']:
        guard()
        sig=signature(pinned(dest/(r['key']+'.jpg'),r['sha256']))
        distance=min((x^y).bit_count() for x in sig for group in known for y in group)
        require(distance==r['distance'] and distance>7 and not tags(r)&seen,r['key'])
        seen.update(tags(r))
        known.append(sig)
    require(len(known)==843,'coverage')
    return seen,known

def build():
    prev=json.loads(pinned(PRIOR/'groups.json','5c6f8fc895ab087fe63eb4f2387f699fdfb3da597dce7e7926ce62eae90ec09b'))
    require(digest(BASE)==prev['page'],'base')
    h,d,t=template(BASE)
    old=d['pin']
    require(old==prev['pin'] and len(d['rows'])==721,'membership')
    d['membership'][old]=sorted(r['key'] for r in d['rows'])
    groups=prev['groups']
    meta=json.loads(pinned(out/'binding.json','63404e184aa599916fb5f1c20aaa6847e436da622526ce69b69b21c80d810ca6'))
    require(not meta['approved'] and digest(out/'labels.zip')==meta['labels'],'labels')
    records=json.loads(pinned(dest/'screen.json',screen))['records']
    used=[]
    with ZipFile(out/'labels.zip') as z:
        for i,(s,r) in enumerate(zip(records,meta['records'],strict=True)):
            k=s['key']
            path=dest/(k+'.jpg')
            require(i==r['index'] and k==r['key'] and digest(path)==s['sha256']==r['image'],k)
            g=dict(group='oi-'+k,batch=dest.name,image=r['image'],keys=[],excluded=r['status']=='hold')
            groups.append(g)
            if g['excluded']:
                require('member' not in r,k)
                continue
            require(r['status']=='held-review' and r['source']==s,k)
            for p,a in [(r['profile'],r)]:
                member=p+'/labels/'+k+'.txt'
                used.append(member)
                raw=z.read(member)
                gt=parse(raw,CLASSES[p],s['size'])
                require(a['member']==member and sha(raw)==a['label'] and gt==a['gt'] and gt,k)
                key=p+'/'+k
                g['keys'].append(key)
                prompt=r['note']
                label=sha(canonical([key,g['group'],r['image'],sha(raw),gt,prompt]))
                d['rows'].append(dict(key=key,profile=p,split='held',role='linked',change='context',
                    source=s['author'],gt=gt,image=r['image'],annotation=sha(raw),label=label,size=s['size'],
                    url=path.resolve().as_uri(),original=path.resolve().as_uri(),pred=[],fp=0,fn=0,
                    group=g['group'],prompt=prompt,paired=False))
        require(sorted(used)==sorted(z.namelist()),'inventory')
    rows=d['rows']
    require(len(rows)==len({r['key'] for r in rows})==728 and len({r['image'] for r in rows})==725,'identity')
    require(len(groups)==len({g['image'] for g in groups})==50 and sum(g['excluded'] for g in groups)==26,'photos')
    assignment={r['key']:r['split'] for r in rows[701:]}
    lock(groups,assignment)
    d['pin']=sha(canonical([old,groups,[r['label'] for r in rows[721:]]]))
    pool=json.loads(pinned(out/'pool.json','35aab6b53379e1a3deab478466ff3dfef3b8fb37dfc10acc2d1b32cbd531621d'))
    require(pool['page']==prev['page'],'plant input')
    d['edgeQueue']=[x['key'] for x in pool['plant'] if x['status']=='needs-review']
    require(len(d['edgeQueue'])==9,'edge queue')
    h=h.replace('复核 · 721','复核 · 728').replace('718 张','725 张').replace('58 条','65 条').replace('联合复核 · 20','联合复核 · 27')
    h=h.replace('<option value="seat">','<option value="context">远景补标 · 7 条</option><option value="crop9">贴边盆栽 · 9 条</option><option value="seat">')
    t=t.replace("m==='all'||","m==='all'||(m==='context'&&r.change==='context')||(m==='crop9'&&data.edgeQueue.includes(r.key))||").replace('six-review-seat-721.json','six-review-context-728.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    doc=dict(approved=False,groups=groups,pin=d['pin'],base=old,page=sha(page),assignment=assignment,
             splits={r['key']:r['split'] for r in rows},components=components(rows),
             trainRoles=sorted(r['key'] for r in rows if r['role']=='train' and r['split']!='train'))
    guard_split(doc,doc['splits'])
    return d,page,doc
if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    counts=intake(d,list(map(Path,sys.argv[1:])))['counts']
    print(doc['page'],{k:dict(v) for k,v in counts.items() if k.endswith('/linked')})



