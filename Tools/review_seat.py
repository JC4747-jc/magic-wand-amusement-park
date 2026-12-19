"""Extend the pinned review without mutating old prompts or decisions."""
from review_linked import (ROOT,PAGE as BASE,OUT as PRIOR,reserved_sources as prior,tags,guard,
    signature,pinned,lock,template,require,digest,canonical,sha,save,intake,Path,json,sys,CLASSES,parse,ZipFile)
from collect_occluded_seat import dest,out
PAGE=ROOT/'six-review-seat-721.html'
OUT=Path('Reports/review-seat-20261219')
screen='ac99b85e9df60a981fb88e756e592be981dbbe8c51a2b6000d31c8a339238d25'
prompts={
    1:dict(room='餐桌四椅，核对后排露出的椅背和前排裁边。',plant='只看窗台两盆，核对竹子容器。排除餐桌花瓶。'),
    6:dict(room='三把办公椅，检查前后两椅交叠扶手。办公桌不标。',plant='两盆白盆植物，排除左侧白色杯子。')}
def reserved_sources():
    seen,known=prior()
    for r in json.loads(pinned(dest/'screen.json',screen))['records']:
        guard()
        sig=signature(pinned(dest/(r['key']+'.jpg'),r['sha256']))
        distance=min((x^y).bit_count() for x in sig for group in known for y in group)
        require(distance==r['distance'] and distance>7 and not tags(r)&seen,r['key'])
        seen.update(tags(r))
        known.append(sig)
    require(len(known)==832,'coverage')
    return seen,known

def build():
    prev=json.loads(pinned(PRIOR/'groups.json','624db2e739571679aa344561d2b7706d048c246574254bcc7a01df6d6f8192a1'))
    require(digest(BASE)==prev['page'],'base')
    h,d,t=template(BASE)
    old=d['pin']
    require(old==prev['pin'] and len(d['rows'])==713,'membership')
    d['membership'][old]=sorted(r['key'] for r in d['rows'])
    groups=prev['groups']
    meta=json.loads(pinned(out/'binding.json','f9106062256a48c21c205ab2d1c436b63ae2731cf415aa407ba2c79673aced29'))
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
                require('targets' not in r,k)
                continue
            require(r['status']=='held-review' and r['source']==s and (len(r['targets'])==2)==(i in prompts),k)
            for p,a in sorted(r['targets'].items(),reverse=True):
                member=p+'/labels/'+k+'.txt'
                used.append(member)
                raw=z.read(member)
                gt=parse(raw,CLASSES[p],s['size'])
                require(a['member']==member and sha(raw)==a['label'] and gt==a['gt'] and gt,k)
                key=p+'/'+k
                g['keys'].append(key)
                prompt=prompts[i][p] if i in prompts else r['note']
                label=sha(canonical([key,g['group'],r['image'],sha(raw),gt,prompt]))
                d['rows'].append(dict(key=key,profile=p,split='held',role='linked',change='seat',
                    source=s['author'],gt=gt,image=r['image'],annotation=sha(raw),label=label,size=s['size'],
                    url=path.resolve().as_uri(),original=path.resolve().as_uri(),pred=[],fp=0,fn=0,
                    group=g['group'],prompt=prompt,paired=i in prompts))
        require(sorted(used)==sorted(z.namelist()),'inventory')
    rows=d['rows']
    require(len(rows)==len({r['key'] for r in rows})==721 and len({r['image'] for r in rows})==718,'identity')
    require(len(groups)==len({g['image'] for g in groups})==39 and sum(g['excluded'] for g in groups)==22,'photos')
    assignment={r['key']:r['split'] for r in rows[701:]}
    lock(groups,assignment)
    d['pin']=sha(canonical([old,groups,[r['label'] for r in rows[713:]]]))
    h=h.replace('复核 · 713','复核 · 721').replace('712 张','718 张').replace('50 条','58 条').replace('双标 · 2 条','双标 · 6 条')
    h=h.replace('<option value="linked">新增实景与家具 · 12 条','<option value="seat">遮挡椅与盆栽 · 8 条</option><option value="linked">联合复核 · 20 条')
    t=t.replace("m==='all'||","m==='all'||(m==='seat'&&r.change==='seat')||").replace('six-review-linked-713.json','six-review-seat-721.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(approved=False,groups=groups,pin=d['pin'],base=old,page=sha(page),assignment=assignment)
if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    counts=intake(d,list(map(Path,sys.argv[1:])))['counts']
    print(doc['page'],{k:dict(v) for k,v in counts.items() if k.endswith('/linked')})

