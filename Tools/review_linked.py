"""Append photo-linked decisions without changing prior labels or revealing reserved photos."""
from review_bug_extremities import PAGE as BASE,ROOT,template,require,save,canonical,digest,sha,parse,CLASSES,intake,Path,json,sys
from collect_dining_tree import baseline,signature,pinned,tags,guard
from zipfile import ZipFile
from collections import Counter
OUT=Path('Reports/review-linked-20261219')
PAGE=ROOT/'six-review-linked-713.html'
SOURCES=[
 ('room-couch-20261219','intake.json','7da00298592a4312d4144d8427f8de63ff92b51c242c5c265ded6cebd03f9baa','759b5628fcb47947ec06639de7b48c503fe5a7e98bace3b397539ca7131559c0'),
 ('dining-tree-20261219','screen.json','196b107924103ec0cf949eebf931449c9086d98c745ba790175cbbe879589f9d','0f84191f2e6a458249b0bd5c405e9cb29f2a386f3f7077023915ad6f187286bf')]

def reserved_sources():
    seen,known=baseline()
    for r in json.loads(pinned(ROOT/SOURCES[1][0]/'screen.json',SOURCES[1][2]))['records']:
        guard()
        sig=signature(pinned(ROOT/SOURCES[1][0]/(r['key']+'.jpg'),r['sha256']))
        distance=min((v^w).bit_count() for v in sig for other in known for w in other)
        require(distance==r['distance'] and distance>7 and not tags(r)&seen,r['key'])
        seen.update(tags(r))
        known.append(sig)
    require(len(known)==818,'prior coverage')
    return seen,known

def lock(groups,assignment):
    keys=[k for g in groups for k in g['keys']]
    require(len(keys)==len(set(keys)) and set(keys)==set(assignment),'membership')
    for g in groups:
        if g['excluded']:
            require(not g['keys'],'unlabelled')
            continue
        values={assignment[k] for k in g['keys']}
        require(len(values)==1 and values<={'held','train','valid','excluded'},g['group'])
    return True

def build():
    require(digest(BASE)=='d57c8cefa2bd23c58dba389b9844f5e66aad1dbb233d596f6359a663a2793ffe','base')
    h,d,t=template(BASE)
    old=d['pin']
    d['membership'][old]=sorted(r['key'] for r in d['rows'])
    groups=[]
    seen=set()
    for batch,filename,cache,pin in SOURCES:
        folder=ROOT/batch
        report=Path('Reports')/batch
        rows=json.loads(pinned(folder/filename,cache))['records']
        doc=json.loads(pinned(report/'binding.json',pin))
        require(not doc['approved'] and digest(report/'labels.zip')==doc['labels'],batch)
        used=[]
        with ZipFile(report/'labels.zip') as archive:
            for i,(s,r) in enumerate(zip(rows,doc['records'],strict=True)):
                path=folder/(s['key']+'.jpg')
                require(i==r['index'] and digest(path)==r['image']==s['sha256'] and not tags(s)&seen,s['key'])
                seen.update(tags(s))
                group='oi-'+s['key']
                g=dict(group=group,batch=batch,image=r['image'],keys=[],excluded=r['status']=='hold')
                groups.append(g)
                if g['excluded']:continue
                require(s==r['source'],group)
                targets=r['targets'] if 'targets' in r else {r['profile']:r}
                for profile,entry in sorted(targets.items(),reverse=True):
                    key=profile+'/'+s['key']
                    member=profile+'/labels/'+s['key']+'.txt'
                    used.append(member)
                    raw=archive.read(member)
                    gt=parse(raw,CLASSES[profile],s['size'])
                    require(entry['member']==member and sha(raw)==entry['label'] and gt==entry['gt'] and gt,key)
                    prompt=r['note']
                    if len(targets)>1:
                        prompt=('只复核家具。中间为单人椅，左右各一张沙发，茶几不标。' if profile=='room'
                            else '只复核室内两盆植物，右侧多茎同盆，排除窗外绿化。')
                    g['keys'].append(key)
                    binding=sha(canonical([key,group,r['image'],sha(raw),gt,prompt]))
                    d['rows'].append(dict(key=key,profile=profile,split='held',role='linked',change='linked',
                        source=s['author'],gt=gt,image=r['image'],annotation=sha(raw),label=binding,size=s['size'],
                        url=path.resolve().as_uri(),original=path.resolve().as_uri(),pred=[],fp=0,fn=0,
                        group=group,prompt=prompt,paired=len(targets)>1))
        require(sorted(used)==sorted(archive.namelist()),batch)
    rows=d['rows']
    added=rows[701:]
    require(len(rows)==len({r['key'] for r in rows})==713 and len({r['image'] for r in rows})==712,'identity')
    require(len(groups)==len({g['image'] for g in groups})==25 and sum(g['excluded'] for g in groups)==14,'photos')
    require(Counter(r['profile'] for r in added)==dict(room=6,tree=3,plant=3),'profile')
    lock(groups,{r['key']:r['split'] for r in added})
    d['pin']=sha(canonical([old,groups,[r['label'] for r in added]]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=h.replace('701 张','713 条 · 712 张').replace('复核 · 701','复核 · 713').replace('全部照片','全部记录')
    h=patch(h,'重点复核 · 38 张','重点复核 · 50 条')
    h=patch(h,'<option value="fabric">','<option value="linked">新增实景与家具 · 12 条</option><option value="paired">同图双标 · 2 条</option><option value="fabric">')
    h=patch(h,'</style>','#sibling{display:block;margin:0 0 8px}#sibling[hidden]{display:none}#original{white-space:nowrap}</style>')
    h=patch(h,'<button id="zoom"','<button hidden id="sibling"></button><button id="zoom"')
    t=patch(t,"const scope={","const scope={linked:'待审 · 未入训练',")
    t=patch(t,"m==='all'||","m==='all'||(m==='paired'&&r.paired)||")
    t=patch(t,"el('compare').hidden=true;","el('compare').hidden=true;el('sibling').hidden=true;")
    t=patch(t,"if(r.change==='newbugs'){","""if(r.role==='linked'){
  el('reason').textContent=r.prompt;
  if(r.paired){
   const other=data.rows.find(x=>x.group===r.group&&x.key!==r.key);
   const btn=el('sibling');
   btn.hidden=false;
   btn.textContent='同图 · 查看'+titles[other.profile]+(entries[other.key]?.decision?'（已记录）':'（待复核）');
   btn.onclick=()=>{
    el('profile').value='';el('mode').value='paired';filter();
    idx=list.indexOf(other);draw()
   }
  }
 }else if(r.change==='newbugs'){""")
    t=patch(t,'six-review-extremities-701.json','six-review-linked-713.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(approved=False,groups=groups,pin=d['pin'],base=old,page=sha(page),
        assignment={r['key']:r['split'] for r in added})
if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'groups.json',canonical(doc))
    counts=intake(d,list(map(Path,sys.argv[1:])))['counts']
    print(doc['page'],{k:dict(v) for k,v in counts.items() if k.endswith('/linked')})

