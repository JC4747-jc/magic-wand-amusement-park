"""Three alternate visible-extremity labels. Keep baseline membership and originals."""
from review_spiders import (PAGE as BASE,ROOT,template,canonical,save,sha,require,intake,
    CLASSES,parse,Path,json,urlsplit,url2pathname,digest)
from recheck_pair_sources import OUT
import sys
PAGE=ROOT/'six-review-tiny.html'
EDIT={
'bugs/inat-photo-317256697':([327,238,370,294],'左侧横伸的足端越过旧框，请排除细蛛丝和砖缝。'),
'bugs/inat-photo-720309638':([260,202,332,248],'核对左上、左下及右下足端。右侧细长触须不计入。'),
'bugs/inat-photo-679293994':([311,230,344,292],'收紧墙面留白，保留下伸长足，右边墙皮剥落处不计入。')}
def build():
    require(digest(BASE)=='836642da3b8897146496b71b2fa73a6d85af3721809f956df905e7d5448bd1a7','page')
    h,d,t=template(BASE)
    base=d['pin']
    d['membership'][base]=[r['key'] for r in d['rows']]
    for pin,keys in d['membership'].items():
        d['membership'][pin]=sorted(set(keys)-EDIT.keys())
    lin=Path('Reports/bugs-lineage-20261218/lineage.json')
    require(digest(lin)=='1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec','lineage')
    lineage=json.loads(lin.read_bytes())
    changes=[]
    for r in d['rows']:
        key=r['key']
        if key not in EDIT:continue
        a,=[v for v in lineage['records'] if v['key']==key[5:]]
        manifest=Path('TrainingData/bugs-'+a['manifest']+'.json')
        require(digest(manifest)==lineage['inputs'][manifest.as_posix()],key)
        m=json.loads(manifest.read_bytes())['rows'][a['index']]
        require(m['key']==a['key'] and r['role']=='train' and r['size']==[640,480] and
            r['label']==a['label'] and digest(Path(m['source_path']))==a['original'] and
            digest(Path(url2pathname(urlsplit(r['url']).path)))==a['image']==r['image'],key)
        box,prompt=EDIT[key]
        x,y,X,Y=box
        cls,old=r['gt'][0]
        raw=(str(CLASSES['bugs'].index(cls))+' '+' '.join(f'{v:.9f}' for v in
            ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+'\n').encode()
        gt=parse(raw,CLASSES['bugs'],r['size'])
        require(gt==[[cls,box]],key)
        save(OUT/(a['key']+'.candidate.txt'),raw)
        label=sha(canonical([key,r['image'],r['label'],gt,sha(raw),prompt]))
        changes.append(dict(key=key,old=r['gt'],old_label=r['label'],candidate=gt,annotation=sha(raw),
            image=r['image'],original=a['original'],author=m['author'],page=m['photo_page'],license=m['license'],prompt=prompt))
        r.update(before=r['gt'],gt=gt,label=label,annotation=sha(raw),change='bounds',prompt=prompt,
                 original=Path(m['source_path']).resolve().as_uri())
    require(len(changes)==3 and len(d['membership'][base])==683,'count')
    d['pin']=sha(canonical([base,changes]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=patch(h,'重点复核 · 20 张','重点复核 · 23 张')
    h=patch(h,'<option value="spiders">','<option value="bounds">小虫修订 · 3 张</option><option value="spiders">')
    t=patch(t,"(m==='change'&&r.change)","(m==='change'&&r.change)||(m==='bounds'&&r.change==='bounds')")
    require(t.count("'foot','dining'")==2,'toggle')
    t=t.replace("'foot','dining'","'foot','dining','bounds'")
    t=patch(t,'six-review-spiders.json','six-review-tiny.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=base,pin=d['pin'],page=sha(page),training_approved=False,records=changes)

def migrate(src,dst,d):
    raw=src.read_bytes()
    intake(template(BASE)[1],[src])
    require(sha(raw)==digest(src) and not dst.exists(),'unsafe migration')
    doc=json.loads(raw.decode('utf-8-sig'))
    for k in EDIT:doc['entries'].pop(k,None)
    with dst.open('xb') as f:f.write(canonical(doc))
    return intake(d,[dst])

if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'binding.json',canonical(doc))
    if sys.argv[1:2]==['--migrate']:
        result=migrate(Path(sys.argv[2]),Path(sys.argv[3]),d)
    else:result=intake(d,list(map(Path,sys.argv[1:])))
    print(doc['page'],result['counts']['bugs/train'])
