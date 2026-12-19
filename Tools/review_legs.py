"""Merge only reviewable rows. Preserve old labels and decisions, including the edge queue."""
from review_context import (PAGE as BASE, OUT as PRIOR, ROOT, guard, signature, pinned, require,
    reserved_sources as prior, template, digest, canonical, sha, save, intake, Path, json, sys,
    CLASSES, parse, ZipFile, components, guard_split)
from label_tiny_invertebrates import dest, out, tags
from urllib.request import url2pathname
from urllib.parse import urlsplit
PAGE=ROOT/'six-review-legs-737.html'
OUT=Path('Reports/review-legs-20261219')
def records():
    return json.loads(pinned(dest/'acquisition.json','ce92995bf7fdfdb74b5e1aba35382011ffbdd8b22bfe4644e744718fea0c14e7'))['records']

def reserved_sources():
    seen,known=prior()
    for r in records():
        guard()
        sig=signature(pinned(dest/(r['key']+'.jpg'),r['sha256']))
        distance=min((x^y).bit_count() for x in sig for group in known for y in group)
        require(distance==r['distance'] and distance>7 and not tags(r)&seen,r['key'])
        seen.update(tags(r))
        known.append(sig)
    require(len(known)==856,'coverage')
    return seen,known

def edge(rows,keys):
    notes=[
        '芦荟上端及多肉盆底触边，背后金色器物无独立植株。',
        '多茎同盆，左右叶尖完整，盆底出画。',
        '叶尖上截，开关左下为影，白盆底可见。',
        '左上叶片与盆底截断，右侧笔筒及墙影排除。',
        '沙发夹缝一盆，右侧多干一盆，右下截断，排除街景。',
        '横向枝尖接近左边，盆体右下截断。',
        '直立枯干上截，蓝盆底止于窗台投影前。',
        '左侧叶盆截断，细叶延伸至车轮，轮胎排除。',
        '白盆下截，右下独立容器无可见植株。']
    result=[]
    for key,note in zip(keys,notes,strict=True):
        r=next(x for x in rows if x['key']==key)
        pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image'])
        w,h=r['size']
        for c,(x,y,X,Y) in r['gt']:
            require(c=='PottedPlant' and 0<=x<X<=w and 0<=y<Y<=h,key)
        result.append(dict(key=key,image=r['image'],gt=r['gt'],note=note))
    require(sum(len(r['gt']) for r in result)==11,'edge')
    return result

def build():
    doc=json.loads(pinned(PRIOR/'groups.json','448299742cd766dfcb81f99a777ea6f4681bb4dc73f219f0fb6bea2f489271f8'))
    require(digest(BASE)==doc['page'],'page')
    h,d,t=template(BASE)
    old=d['pin']
    rows=d['rows']
    require(old==doc['pin'] and len(rows)==728,'base')
    d['membership'][old]=sorted(r['key'] for r in rows)
    meta=json.loads(pinned(out/'binding.json','e4b1fd45ddcc9f68242fe3b35177d663a80fc914e35c9207a39f886763c2a5ce'))
    require(not meta['approved'] and digest(out/'labels.zip')==meta['labels'],'labels')
    used=[]
    with ZipFile(out/'labels.zip') as z:
        for i,(s,r) in enumerate(zip(records(),meta['records'],strict=True)):
            k=s['key']
            path=dest/(k+'.jpg')
            require(i==r['index'] and k==r['key'] and digest(path)==s['sha256']==r['image'],k)
            g=dict(group=s['group'],batch=dest.name,image=r['image'],keys=[],excluded=r['status']=='hold')
            doc['groups'].append(g)
            if g['excluded']:
                require('member' not in r,k)
                continue
            require(r['status']=='held-review' and r['source']==s and r['profile']=='bugs',k)
            key='bugs/'+k
            member='bugs/labels/'+k+'.txt'
            raw=z.read(member)
            gt=parse(raw,CLASSES['bugs'],s['size'])
            require(r['member']==member and sha(raw)==r['label'] and gt==r['gt'] and gt,k)
            used.append(member)
            g['keys'].append(key)
            prompt=r['note']
            label=sha(canonical([key,g['group'],r['image'],sha(raw),gt,prompt]))
            rows.append(dict(key=key,profile='bugs',split='held',role='linked',change='legs',
                source=s['author'],gt=gt,image=r['image'],annotation=sha(raw),label=label,size=s['size'],
                url=path.resolve().as_uri(),original=path.resolve().as_uri(),pred=[],fp=0,fn=0,
                group=g['group'],prompt=prompt,paired=False))
            doc['assignment'][key]=doc['splits'][key]='held'
        require(sorted(used)==sorted(z.namelist()),'inventory')
    require(len(rows)==len({r['key'] for r in rows})==737 and len({r['image'] for r in rows})==734,'identity')
    d['pin']=sha(canonical([old,doc['groups'],[r['label'] for r in rows[728:]]]))
    h=h.replace('复核 · 728','复核 · 737').replace('725 张','734 张').replace('65 条','74 条').replace('联合复核 · 27','联合复核 · 36')
    h=h.replace('<option value="context">','<option value="legs">蜘蛛足端 · 9 条</option><option value="context">')
    t=t.replace("m==='all'||","m==='all'||(m==='legs'&&r.change==='legs')||").replace('six-review-context-728.json','six-review-legs-737.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    doc.update(pin=d['pin'],base=old,page=sha(page),components=components(rows))
    guard_split(doc,doc['splits'])
    return d,page,doc

if __name__=='__main__':
    reserved_sources()
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    save(OUT/'edge.json',canonical(dict(approved=False,independent=False,unchanged=edge(d['rows'],d['edgeQueue']))))
    counts=intake(d,list(map(Path,sys.argv[1:])))['counts']
    print(doc['page'],len(doc['components']),dict(counts['bugs/linked']))
