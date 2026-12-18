"""Extend the versioned six-profile review without changing any training split."""
from review_changes import (NEW as BASE, template, canonical, save, sha, require, intake, CLASSES,
    parse, Path, json, urlsplit, url2pathname, digest, unique, read)
import sys

PAGE=BASE.with_name('six-review-dense.html')
OUT=Path('Reports/review-dense-20261218')
BUG='bugs/inat-photo-746683950'
TABLE='room/601f47f5b112ecf9'
RECHECK={BUG,TABLE}

def previous():
    require(digest(BASE)=='f4b9a3ceaf4795f66f89179bcb485b2d57eeb521f85763a52fc1e6ff66b94ccd','base')
    return template(BASE)

def build():
    h,d,t=previous()
    rows={r['key']:r for r in d['rows']}
    base=d['pin']
    d['membership'][base]=sorted(rows)
    for pin,keys in d['membership'].items():
        d['membership'][pin]=sorted(set(keys)-RECHECK)
    root=Path('Reports/six-win-compare-bugaudit-20261218-1')
    foot=read(root/'foot.json','8df690cd6225f8f7b60b49bf1ffed1876451f287406312256293f8a805a7ba5a')
    b=rows[BUG]
    raw=(root/(foot['key']+'.proposed.txt')).read_bytes()
    require(sha(raw)==foot['new_label'] and foot['image']==b['image'] and foot['old_label']==b['label'],'foot')
    gt=parse(raw,CLASSES['bugs'],b['size'])
    require(gt==[['Cockroach',foot['after']]] and list(map(round,b['gt'][0][1]))==foot['before'],'foot coordinates')
    b.update(before=b['gt'],gt=gt,label=sha(raw),change='foot',
             prompt='请核对蟑螂足部、触角与身体边缘。切换原框后可对照上下边界。')
    rows[TABLE].update(change='scope',prompt='右侧高脚桌未标为餐桌。请核对用途和左边缘椅子。需要补框时选“需修订”并备注。')
    dense=read('Reports/room-dense-20261218/labels.json','08d14999ad45c2a90b49e38a30be80dd8734e36ced37a5c58541570ff9da747f')
    require(dense['names']==list(CLASSES['room']) and not dense['training_approved'],'profile')
    for rec in dense['records']:
        uid=str(rec['id'])
        raw=(PAGE.parent/'room-dense-20261218'/(uid+'.txt')).read_bytes()
        gt=parse(raw,CLASSES['room'],rec['size'])
        require(sha(raw)==rec['label_sha'] and gt==[['chair' if i else 'dining table',box]
                 for i,box in enumerate(rec['boxes_xyxy'])],uid)
        key='room/dense-'+uid
        row=dict(profile='room',key=key,split='held',role='dense',gt=gt,pred=[],fp=0,fn=0,
            image=rec['sha256'],label=sha(raw),size=rec['size'],source=rec['author']+' · Commons '+uid,
            url=Path(rec['path']).resolve().as_uri(),change='dense',
            prompt=('圆桌和十把椅子。请核对右侧局部台面是否属于餐桌。' if uid=='167526092'
                    else '长桌和十二把椅子。请核对后排椅背分界及右侧重叠的椅腿。'))
        rows[key]=row
        d['rows'].append(row)
    require(len(rows)==len(d['rows'])==len({r['image'] for r in d['rows']})==676,'inventory')
    changes={}
    for k,r in rows.items():
        u=urlsplit(r['url'])
        require(u.scheme=='file' and not u.netloc and digest(Path(url2pathname(u.path)))==r['image'],k)
        if 'prompt' in r:
            r['annotation']=r['label']
            r['label']=sha(canonical([r['change'],r['image'],r['annotation'],r['gt'],r.get('before'),r['prompt']]))
            changes[k]=r['label']
    d['pin']=sha(canonical([base,changes]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=h.replace('674','676').replace('重点复核 · 2 张','重点复核 · 6 张')
    h=patch(h,'<option value="full">','<option value="dense">密集餐桌</option><option value="full">')
    t=patch(t,'const scope={',"const scope={dense:'暂存难例 · 不入训练',")
    t=patch(t,"if(r.change==='chair'){","""if(r.change==='dense'||r.change==='scope'){
  el('reason').textContent=r.prompt;
  el('decision').options[1].textContent=r.change==='scope'?'保留现有标注':'认可难例标注';
 }else if(r.change==='chair'||r.change==='foot'){""")
    t=patch(t,"  el('decision').options[1].textContent='认可候选框';","""  if(!oldView&&r.change==='foot')el('reason').textContent=r.prompt;
  el('decision').options[1].textContent='认可候选框';""")
    t=patch(t,"scope[r.role]+' · '+r.gt.length","scope[r.role]+' · '+(oldView?r.before:r.gt).length")
    t=patch(t,"six-review-changes.json","six-review-dense.json")
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=base,pin=d['pin'],page=sha(page),changed=changes)

def migrate(src,dst):
    old=previous()[1]
    raw=src.read_bytes()
    intake(old,[src])
    require(sha(raw)==digest(src),'receipt changed')
    doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
    omitted=sorted(RECHECK.intersection(doc['entries']))
    for k in omitted:del doc['entries'][k]
    save(dst,canonical(doc))
    return omitted

if __name__=='__main__':
    data,page,report=build()
    save(PAGE,page)
    save(OUT/'binding.json',canonical(report))
    args=sys.argv[1:]
    if args[:1]==['--migrate']:
        src,dst=map(Path,args[1:])
        print('Review again:',migrate(src,dst))
        args=[str(dst)]
    print(PAGE,report['page'])
    print(json.dumps(intake(data,list(map(Path,args))),sort_keys=True))
