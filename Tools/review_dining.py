"""Expand three two-chair probes into held dining candidates for review."""
from review_plant_edges import (PAGE as BASE,ROOT,template,canonical,save,sha,require,intake,
    CLASSES,parse,Path,json,urlsplit,url2pathname,digest,Image,ImageDraw)
import sys
OUT=Path('Reports/review-dining-r1-20261218')
PAGE=ROOT/'six-review-dining-r1.html'
# Visible extents only. The first two entries identify the original target pair.
ANNOTATIONS={
1020914:([(64,110,222,378),(246,112,403,371),(0,108,78,271),
          (83,109,198,249),(101,108,127,170),(294,109,351,239),(294,110,325,169)],
         (99,152,385,378),'核对靠墙单椅、桌边左右各三把及桌腿。桌布算桌面覆盖物。中后排椅背严重重叠，检查可见座面与椅腿归属。'),
4784878:([(232,164,390,320),(307,142,409,305),(98,136,207,320),
          (108,132,189,234),(194,139,231,161)],(158,151,345,320),
         '左边两把重叠，后方仅见靠背，右后方椅腿与前椅交叉。核对蕾丝桌布下桌腿。右边缘搁架未作椅子。'),
152000275:([(3,222,235,465),(268,209,485,475),(58,151,122,232),
            (103,110,150,168),(339,104,396,165),(356,143,418,229)],(15,101,451,504),
           '核对六把餐椅和桌架。左右贴边软包家具无法凭局部认定单椅或沙发，整图保持隔离，不把未框区域当作负例。')}
def build():
    require(digest(BASE)=='1cd09bd532988db7936ade114e0d29d8e2b9b92a398459f7884fd0f8aad8b7d8','base')
    h,d,t=template(BASE)
    rows={x['key']:x for x in d['rows']}
    prev=d['pin']
    d['membership'][prev]=sorted(rows)
    changes=[]
    for uid,(chairs,table,note) in ANNOTATIONS.items():
        key='room/probe-'+str(uid)
        r=rows[key]
        p=Path(url2pathname(urlsplit(r['url']).path))
        require(r['role']=='partial' and len(r['gt'])==2 and digest(p)==r['image'],key)
        src,=[x for x in json.loads((p.parent/'commons.json').read_bytes())['records'] if x['id']==uid]
        require(src['sha256']==r['image'] and src['author']==r['source'],key)
        w,H=r['size']
        boxes=[['chair',list(b)] for b in chairs]+[['dining table',list(table)]]
        raw=''.join(str(CLASSES['room'].index(c))+' '+' '.join(f'{a:.9f}' for a in
            ((x+X)/(2*w),(y+Y)/(2*H),(X-x)/w,(Y-y)/H))+'\n' for c,(x,y,X,Y) in boxes).encode()
        require(parse(raw,CLASSES['room'],r['size'])==boxes,key)
        save(OUT/'labels'/f'{uid}.candidate.txt',raw)
        label=sha(canonical([key,r['image'],r['label'],sha(raw),boxes,note]))
        changes.append(dict(key=key,old_label=r['label'],old=r['gt'],label=label,boxes=boxes,
            source={k:src[k] for k in ('author','source_page','license','sha256')},prompt=note,annotation=sha(raw)))
        r.update(before=r['gt'],gt=boxes,label=label,annotation=sha(raw),change='dining',role='dining',split='held',prompt=note)
        # Local annotation QA only, no source image redistribution.
        im=Image.open(p).convert('RGB')
        require(im.size==(w,H),key)
        draw=ImageDraw.Draw(im)
        for i,(c,b) in enumerate(boxes,1):
            color='#ffe082' if c=='dining table' else '#37ffba'
            draw.rectangle(b,outline=color,width=2)
            draw.text((b[0]+2,b[1]+2),str(i),fill=color,stroke_width=1,stroke_fill='black')
        im.save(ROOT/f'dining-check-{uid}.png')
    for pin,keys in d['membership'].items():
        d['membership'][pin]=sorted(set(keys)-{x['key'] for x in changes})
    require(len(rows)==685 and len(d['membership'][prev])==682,'membership')
    d['pin']=sha(canonical([prev,[x['label'] for x in changes]]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=patch(h,'重点复核 · 15 张','重点复核 · 18 张')
    h=patch(h,'<option value="plants">','<option value="dining">餐桌补框 · 3 张</option><option value="plants">')
    t=patch(t,'const scope={',"const scope={dining:'餐厅扩标 · 待审禁入训练',")
    t=patch(t,"r.change==='chair'||r.change==='foot'","['chair','foot','dining'].includes(r.change)")
    t=patch(t,"if(!oldView&&r.change==='foot')","if(!oldView&&['foot','dining'].includes(r.change))")
    t=patch(t,'six-review-plants.json','six-review-dining.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=prev,pin=d['pin'],page=sha(page),training_approved=False,records=changes)

def migrate(src,dst,d):
    prev=template(BASE)[1]
    raw=src.read_bytes()
    intake(prev,[src])
    require(digest(src)==sha(raw) and not dst.exists(),'changed receipt or occupied output')
    doc=json.loads(raw.decode('utf-8-sig'))
    for uid in ANNOTATIONS:doc['entries'].pop('room/probe-'+str(uid),None)
    with dst.open('xb') as f:f.write(canonical(doc))
    return intake(d,[dst])

if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'binding.json',canonical(doc))
    if sys.argv[1:2]==['--migrate']:
        result=migrate(Path(sys.argv[2]),Path(sys.argv[3]),d)
    else:result=intake(d,list(map(Path,sys.argv[1:])))
    print(doc['page'],result['counts']['room/dining'])
