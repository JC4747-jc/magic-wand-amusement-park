"""Visible-leg review in original coordinates. Keep ambiguous frames out of YOLO."""
from review_confuser_replay import PAGE as BASE,ROOT,template,require,save,json,canonical,digest,Path
from review_bug_confusers import dest,sha,parse,CLASSES,intake
from acquire_bug_confusers import pinned,signature,prior,aliases
from math import floor,ceil
import sys

PAGE=ROOT/'six-review-extremities-701.html'
OUT=Path('Reports/bug-extremities-20261219')
SRC=Path('Reports/bug-confusers-20261219')
# Outer visible extents in source pixels. Unknown endpoints are never extrapolated.
checks={
 0:('hold',None,'木板右下长足个体上方另有小型八足状虫体，左上与下沿有残肢，不能保证整图标全。'),
 5:('keep',[183,282,524,679],'左足伸入竖板，右下足止于木缝附近，竖直下足到横板。排除丝线。'),
 6:('candidate',[151,75,712,687],'上伸足在暗纹中渐隐，按可见段标注。请核对左侧横足、上伸足和右下足。'),
 8:('hold',None,'腹部可见，左足与蛛丝重合，上伸足与木屑混合，右下足在网下中断。'),
 10:('keep',[268,343,619,824],'左下足延入地毯，上方弧线与足尖分离，最下足到地毯纤维。')}
def project(r,box):
    x,y,R,B=r['content']
    w,h=r['size']
    l,t,a,b=box
    return [x+floor(l*(R-x)/w),y+floor(t*(B-y)/h),x+ceil(a*(R-x)/w),y+ceil(b*(B-y)/h)]

def build():
    require(digest(BASE)=='4c7d169274d2f5dcd3a5cee07ee8b7da9f7a4685be86cb5b0e11354680547410','base')
    h,d,t=template(BASE)
    rows=json.loads(pinned(SRC/'binding.json','6d7ad7711603db43d6dfbdeeb68e710a652ebaae7ea660ac9401da0ca890b093'))['records']
    seen,known,_=prior()
    sigs=[signature(pinned(dest/'frames'/(r['key']+'.jpg'),r['frame'])) for r in rows]
    audit=[]
    for i,(action,extent,note) in checks.items():
        r=rows[i]
        k='bugs/'+r['key']
        pinned(dest/(r['key']+'.jpg'),r['sha256'])
        record=dict(index=i,key=k,action=action,original=r['sha256'],frame=r['frame'],group=r['group'],
                    sourceExtent=extent,note=note,size=r['size'],content=r['content'])
        audit.append(record)
        if r['role']=='hold':
            tags=aliases([r['group'],r['author'],r['source_page']])
            distance=min((a^b).bit_count() for a in sigs[i] for s in known+sigs[:i]+sigs[i+1:] for b in s)
            require(not tags&seen and distance>7 and all(x['key']!=k for x in d['rows']),k)
            record.update(minFrameDistance=distance)
        if action=='hold':
            require(r['role']=='hold' and 'gt' not in r,k)
            continue
        box=project(r,extent)
        record.update(projected=box)
        if action=='keep':
            old,=[x for x in d['rows'] if x['key']==k]
            require(old['image']==r['frame'] and old['gt']==r['gt'],k)
            original=old['gt'][0][1]
            margin=[(a-b)*(1 if j<2 else -1) for j,(a,b) in enumerate(zip(box,original))]
            require(all(0<=v<=5 for v in margin),str(margin))
            record.update(kept=original,margins=margin)
    r=rows[6]
    k='bugs/'+r['key']
    box=project(r,checks[6][1])
    x,y,X,Y=box
    label=('1 '+' '.join(f'{v:.9f}' for v in ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+'\n').encode()
    gt=[['Spider',box]]
    require(parse(label,CLASSES['bugs'],[640,480])==gt,k)
    prompt=checks[6][2]
    pin=d['pin']
    d['membership'][pin]=sorted(x['key'] for x in d['rows'])
    binding=sha(canonical([k,r['frame'],r['sha256'],'longlegs',gt,sha(label),prompt]))
    d['rows'].append(dict(key=k,profile='bugs',split='held',role='longlegs',change='newbugs',
        source=r['author'],image=r['frame'],gt=gt,annotation=sha(label),label=binding,prompt=prompt,
        size=[640,480],pred=[],fp=0,fn=0,url=(dest/'frames'/(r['key']+'.jpg')).resolve().as_uri(),
        original=(dest/(r['key']+'.jpg')).resolve().as_uri()))
    d['pin']=sha(canonical([pin,k,binding]))
    require(len({x['image'] for x in d['rows']})==701,'unique')
    h=h.replace('700','701').replace('新增虫类 · 14','新增虫类 · 15').replace('蜘蛛 · 8','蜘蛛 · 9').replace('重点复核 · 37','重点复核 · 38')
    h=h.replace('<option value="focus">','<option value="fabric">织物蜘蛛 · 1 张</option><option value="focus">')
    t=t.replace("m==='all'||","m==='all'||(m==='fabric'&&r.key==='"+k+"')||").replace('six-review-replay-700.json','six-review-extremities-701.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,label,dict(approved=False,base=pin,pin=d['pin'],page=sha(page),candidate=k,
        candidateLabel=sha(label),checks=audit)

if __name__=='__main__':
    d,page,label,doc=build()
    save(PAGE,page)
    save(OUT/'inat-photo-728420970.candidate.txt',label)
    save(OUT/'audit.json',canonical(doc))
    print(doc['page'],intake(d,list(map(Path,sys.argv[1:])))['counts']['bugs/longlegs'])
    for x in doc['checks']:print(x['index'],x.get('projected'),x.get('margins'))

