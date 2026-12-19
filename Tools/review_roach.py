"""Bind CC0 cockroach media to observation IDs, including historical split constraints."""
from review_legs import (PAGE as BASE, OUT as PRIOR, ROOT, pinned, require, template, digest,
    canonical, sha, save, intake, Path, json, sys, CLASSES, parse, ZipFile, components,
    guard_split as base_guard)
from label_roach_field import dest, out, reserved_sources as baseline
from audit_review_sources import aliases
import re
PAGE=ROOT/'six-review-roach-749.html'
OUT=Path('Reports/review-roach-20261219')
query='https://api.inaturalist.org/v1/observations/333281850,335608214,344315128,358515141,393324540,335160729,338444978,339271198,338063392,341227459,345792074,335347841'
pin='2aceef5b55e8de4877935d18829a621fb1fa3a93b62b6e3287337ff9c4fcbc82'
binding='3eb5e71b2684c18f14b9821c6baea473b10671ce71a27d4ba6e862734c35a744'

def observers():
    obs=json.loads(pinned(Path('.codex-tmp/roach-observers.json'),pin))['results']
    byid={str(o['id']):o for o in obs}
    require(len(byid)==len(obs)==12 and set(byid)==set(query.split('/')[-1].split(',')),'observers')
    index=json.loads(pinned(Path('Reports/six-active-20261218/index.json'),
        'de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740'))
    test=pinned(Path('Reports/six-test-lock-20261218/test.json'),
        '69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
    result={}
    for r in json.loads(pinned(out/'binding.json',binding))['records']:
        if r['status']=='hold':continue
        s=r['source']
        o=byid.pop(s['source_page'].split('/')[-1])
        require(o['quality_grade']=='research' and o['taxon']['name']==s['taxon'],r['key'])
        [photo]=[p for p in o['photos'] if 'inat-photo-'+str(p['id'])==r['key']]
        require(photo['license_code']=='cc0',r['key'])
        group='inat-observer-'+str(o['user']['id'])
        require(not re.search(group.encode()+rb'(?!\d)',test),'reserved observer')
        links=[dict(origin=k,key=x['profile']+'/'+x['id'],split=x['split'])
               for k in ['records','legacy_not_exported'] for x in index[k]
               if re.search(group+r'(?!\d)',json.dumps(x))]
        result['bugs/'+r['key']]=dict(group=group,login=o['user']['login'],links=links)
    require(not byid and len({v['group'] for v in result.values()})==12,'unique')
    return result

def reserved_sources():
    seen,known=baseline()
    for item in observers().values():
        seen.update(aliases([item['group'],item['login']]))
    return seen,known

def guard_split(doc,assignment):
    base_guard(doc,assignment)
    require(doc['observers']==observers(),'observer binding')
    for key,v in doc['observers'].items():
        for link in v['links']:
            require(assignment[key] in {'held','excluded',link['split']},'historical split '+key)
    return True

def build():
    doc=json.loads(pinned(PRIOR/'groups.json','ee4909af50f1081cdfb95930e1219dee05e78510a5105094031d6c0c782a61ff'))
    require(digest(BASE)==doc['page'],'page')
    h,d,t=template(BASE)
    old=d['pin']
    rows=d['rows']
    require(old==doc['pin'] and len(rows)==737,'base')
    d['membership'][old]=sorted(r['key'] for r in rows)
    meta=json.loads(pinned(out/'binding.json',binding))
    require(not meta['approved'] and digest(out/'labels.zip')==meta['labels'],'labels')
    used=[]
    doc['observers']=observers()
    with ZipFile(out/'labels.zip') as z:
        for i,r in enumerate(meta['records']):
            k=r['key']
            key='bugs/'+k
            info=doc['observers'].get(key)
            g=dict(group=info['group'] if info else k,batch=dest.name,image=r['image'],keys=[],excluded=r['status']=='hold')
            doc['groups'].append(g)
            if g['excluded']:
                require('member' not in r,k)
                continue
            s=r['source']
            path=ROOT/s['folder']/(k+'.jpg')
            require(info and i==r['index'] and k==s['key'] and digest(path)==s['sha256']==r['image'],k)
            require(r['status']=='held-review' and r['profile']=='bugs',k)
            member='bugs/labels/'+k+'.txt'
            raw=z.read(member)
            gt=parse(raw,CLASSES['bugs'],s['size'])
            require(r['member']==member and sha(raw)==r['label'] and gt==r['gt'] and gt,k)
            used.append(member)
            g['keys'].append(key)
            prompt=r['note']
            label=sha(canonical([key,g['group'],r['image'],sha(raw),gt,prompt]))
            rows.append(dict(key=key,profile='bugs',split='held',role='linked',change='roach',
                source=' | '.join([g['group'],info['login'],s['author']]),gt=gt,image=r['image'],annotation=sha(raw),label=label,size=s['size'],
                url=path.resolve().as_uri(),original=path.resolve().as_uri(),pred=[],fp=0,fn=0,
                group=g['group'],prompt=prompt,paired=False))
            doc['assignment'][key]=doc['splits'][key]='held'
        require(sorted(used)==sorted(z.namelist()),'inventory')
    require(len(rows)==len({r['key'] for r in rows})==749 and len({r['image'] for r in rows})==746,'identity')
    d['pin']=sha(canonical([old,doc['groups'],[r['label'] for r in rows[737:]]]))
    h=h.replace('复核 · 737','复核 · 749').replace('734 张','746 张').replace('74 条','86 条').replace('联合复核 · 36','联合复核 · 48')
    h=h.replace('<option value="legs">','<option value="roach">蟑螂实拍 · 12 条</option><option value="legs">')
    t=t.replace("m==='all'||","m==='all'||(m==='roach'&&r.change==='roach')||").replace('six-review-legs-737.json','six-review-roach-749.json')
    # Keep the A/P marker off the subject when it occupies much of a small box.
    require(t.count('let ty=base;')==1,'marker template')
    t=t.replace('let ty=base;', '''let ty=base;
   const tiny=!enlarged && Math.min(X-x,Y-y)<4*sz;
   const outside=tiny ? [y-.5*sz,Y+1.45*sz].filter(v=>v>=sz && v<h-.35*sz) : [];''')
    t=t.replace('const candidate=base+', 'const candidate=outside[n] ?? base+')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    doc.update(pin=d['pin'],base=old,page=sha(page),components=components(rows))
    guard_split(doc,doc['splits'])
    return d,page,doc

if __name__=='__main__':
    reserved_sources()
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    tests=[]
    for k,v in doc['observers'].items():
        for link in v['links']:
            allowed=link['split']
            guard_split(doc,{**doc['splits'],k:allowed})
            wrong='valid' if allowed=='train' else 'train'
            try:guard_split(doc,{**doc['splits'],k:wrong})
            except ValueError:tests.append([k,wrong])
            else:raise ValueError('leak')
    require(len(tests)==2,'coverage')
    save(OUT/'checks.json',canonical(dict(approved=False,query=query,sha256=pin,page=sha(page),
        rejected=tests,components=len(doc['components']),binding=binding)))
    print(doc['page'],len(doc['components']),tests)
    print(dict(intake(d,list(map(Path,sys.argv[1:])))['counts']['bugs/linked']))

