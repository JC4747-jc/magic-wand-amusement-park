from review_roach import (PAGE as BASE,OUT as PRIOR,ROOT,pinned,require,template,digest,
    canonical,sha,save,intake,Path,json,sys,CLASSES,parse,ZipFile,components,guard_split)
from select_roach_distance import dest,out,selection,full,prior,signature,tags
OUT=Path('Reports/review-distance-20261219')
PAGE=ROOT/'six-review-distance-757.html'
binding='740d128d8b535a68fd252e8eabf43408b1a17d4d6bff638659f1946f3214c7b6'
def reserved_sources():
    seen,known=prior()
    for r in json.loads(pinned(dest/'all-screen.json','675d624235e8f309ee8f377f836c367ebfa59d52551bcd0816ba55989cb2c8dc'))['records']:
        require(not tags(r)&seen,r['key'])
        seen.update(tags(r))
    for r in json.loads(pinned(out/'binding.json',binding))['records']:
        known.append(signature(pinned(dest/(r['key']+'.jpg'),r['image'])))
    require(len(known)==884,'photos')
    return seen,known

def build():
    doc=json.loads(pinned(PRIOR/'groups.json','8de67e1654f84e9e546a05dea2b423376f37bc1b79f82e6023c4ed17ae1ca357'))
    require(digest(BASE)==doc['page'],'base')
    h,d,t=template(BASE)
    rows=d['rows']
    old=d['pin']
    require(old==doc['pin'] and len(rows)==749,'base')
    d['membership'][old]=sorted(r['key'] for r in rows)
    meta=json.loads(pinned(out/'binding.json',binding))
    require(not meta['approved'] and digest(out/'labels.zip')==meta['labels'],'labels')
    used=[]
    with ZipFile(out/'labels.zip') as z:
        for s,r in zip(full(selection),meta['records'],strict=True):
            k=s['key']
            path=dest/(k+'.jpg')
            key='bugs/'+k
            require(k==r['key'] and s['sha256']==r['image'],k)
            g=dict(group=s['group'],batch=dest.name,image=r['image'],keys=[],excluded=r['status']=='hold')
            doc['groups'].append(g)
            if g['excluded']:
                require('member' not in r,k)
                continue
            require(s==r['source'] and r['status']=='held-review',k)
            member='bugs/labels/'+k+'.txt'
            raw=z.read(member)
            gt=parse(raw,CLASSES['bugs'],s['size'])
            require(r['member']==member and sha(raw)==r['label'] and gt==r['gt'] and gt,k)
            used.append(member)
            g['keys'].append(key)
            prompt=r['note']
            label=sha(canonical([key,g['group'],r['image'],sha(raw),gt,prompt]))
            rows.append(dict(key=key,profile='bugs',split='held',role='linked',change='distance',
                source=' | '.join([g['group'],s['login'],s['author']]),gt=gt,image=r['image'],
                annotation=sha(raw),label=label,size=s['size'],url=path.resolve().as_uri(),
                original=path.resolve().as_uri(),pred=[],fp=0,fn=0,group=g['group'],prompt=prompt,paired=False))
            doc['assignment'][key]=doc['splits'][key]='held'
        require(sorted(used)==sorted(z.namelist()),'inventory')
    require(len(rows)==len(set(r['key'] for r in rows))==757 and len(set(r['image'] for r in rows))==754,'photos')
    d['pin']=sha(canonical([old,doc['groups'],[r['label'] for r in rows[749:]]]))
    h=h.replace('复核 · 749','复核 · 757').replace('746 张','754 张').replace('86 条','94 条').replace('联合复核 · 48','联合复核 · 56')
    h=h.replace('<option value="roach">','<option value="distance">环境中的蟑螂 · 8 条</option><option value="roach">')
    t=t.replace("m==='all'||","m==='all'||(m==='distance'&&r.change==='distance')||").replace('six-review-roach-749.json','six-review-distance-757.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    doc.update(pin=d['pin'],base=old,page=sha(page),components=components(rows))
    guard_split(doc,doc['splits'])
    return d,page,doc

if __name__=='__main__':
    reserved_sources()
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    print(doc['page'],len(doc['components']))
    print(dict(intake(d,list(map(Path,sys.argv[1:])))['counts']['bugs/linked']))

