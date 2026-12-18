"""Versioned, local-only review for edge truncation and partial plant targets."""
from review_dense import (PAGE as BASE, template, canonical, save, sha, require, intake,
    CLASSES, parse, Path, json, urlsplit, url2pathname, digest, read)
from PIL import Image, ImageDraw
import sys

PAGE=BASE.with_name('six-review-plants.html')
OUT=Path('Reports/review-plant-edges-20261218')
ROOT=PAGE.parent
SCOPE={
40962447:'只看上排指定的 11 盆。跳过被挡的第三盆、远端和地面花盆。',
108987691:'只看架上前后两排各四盆。排除左边缘残缺植株和右下角空盆沿。',
125417690:'只看窗前八盆。多茎同盆算一个目标，留意后排花盆与前排枝叶。',
97433742:'只看右侧方盆及其枝叶。前景叶片挡住的其他花盆不参与计分。'}
EXTRA={
10191718:([[0,121,232,587],[114,299,264,511],[279,208,410,478],[356,241,520,454],
           [90,395,459,720],[428,37,919,720]],'窗台后排四盆，前排两盆。核对左侧截断的枝条、前景短茎和右后方的幼苗。'),
51376951:([[258,0,617,692],[510,403,768,720]],'芦荟和多肉各一盆。检查顶部叶尖和底部盆沿，排除后方金色容器。'),
55021393:([[15,32,936,903]],'逆光下多根茎共用一个盆。核对最外侧叶尖和底部被截断的盆体。'),
138142501:([[96,0,547,572]],'只框植物与盆体，留意上方被截断的叶片和左侧投影。'),
113061897:([[0,0,678,960]],'左侧叶片和底部花盆贴边。核对是否误含右侧笔筒或墙上影子。'),
97433742:([[290,73,500,295]],SCOPE[97433742])}

def build():
    require(digest(BASE)=='5bb815a2dd43265824c70e840a467036e77ce0e1cb6a8e017bffc30525450547','base')
    h,d,t=template(BASE)
    base=d['pin']
    require(len(d['rows'])==676,'prior')
    d['membership'][base]=sorted(r['key'] for r in d['rows'])
    for r in d['rows']:
        u=urlsplit(r['url'])
        require(u.scheme=='file' and not u.netloc and digest(Path(url2pathname(u.path)))==r['image'],r['key'])
    pool=read(ROOT/'density-held-only.json','77365399bc98e0470e586cf986219daf809e06731a8d1de44163f32793507463')
    dense=read('Reports/plant-dense-20261218/labels.json','03096b819237da583733aea5ece81e9969b0d46af502652bc63e6295dd8232a1')
    prior={x['id']:x for x in dense['records']}
    require(len(prior)==3 and not prior.keys()&EXTRA.keys(),'selection')
    additions=[]
    sheet=Image.new('RGB',(1080,930),'#101920')
    for i,uid in enumerate([*prior,*EXTRA]):
        rec,=[x for x in pool if x['id']==uid and 'plant-' in x['path']]
        p=Path(rec['path'])
        require(digest(p)==rec['sha256'] and p.resolve().is_relative_to(ROOT.resolve()),uid)
        im=Image.open(p).convert('RGB')
        w,H=im.size
        require([w,H]==rec['size'],uid)
        role='target' if uid in SCOPE else 'edge'
        if uid in prior:
            before=prior[uid]
            raw=(ROOT/'plant-dense-20261218'/f'{uid}.partial.txt').read_bytes()
            require(sha(raw)==before['label_sha'] and rec['sha256']==before['sha256'],uid)
            boxes,prompt=before['boxes_xyxy'],SCOPE[uid]
        else:
            boxes,prompt=EXTRA[uid]
            raw=''.join('0 '+' '.join(f'{v:.9f}' for v in
                ((x+X)/(2*w),(y+Y)/(2*H),(X-x)/w,(Y-y)/H))+'\n' for x,y,X,Y in boxes).encode()
            save(OUT/'labels'/f'{uid}.{role}.txt',raw)
        gt=parse(raw,CLASSES['plant'],rec['size'])
        require(gt==[['PottedPlant',box] for box in boxes],uid)
        key=f'plant/held-{uid}'
        label=sha(canonical([key,role,rec['sha256'],sha(raw),gt,prompt]))
        d['rows'].append(dict(key=key,profile='plant',role=role,split='held',change='plants',
            annotation=sha(raw),label=label,image=rec['sha256'],size=rec['size'],gt=gt,pred=[],
            prompt=prompt,source=rec['author']+' · Commons '+str(uid),url=p.resolve().as_uri()))
        additions.append(dict(key=key,scope=role,source=rec,annotation=sha(raw),binding=label,boxes=boxes,prompt=prompt))
        draw=ImageDraw.Draw(im)
        for j,box in enumerate(boxes):
            draw.rectangle(box,outline=['cyan','yellow','magenta','lime'][j%4],width=4)
        im.thumbnail((356,284))
        a,b=i%3*360,i//3*310
        sheet.paste(im,(a,b))
        ImageDraw.Draw(sheet).text((a,b+285),f'{uid}   {role}   {len(boxes)}','white')
    require(len(d['rows'])==len({r['key'] for r in d['rows']})==len({r['image'] for r in d['rows']})==685,'duplicates')
    sheet.save(ROOT/'plants-review-grid.png')
    d['pin']=sha(canonical([base,[r['binding'] for r in additions]]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=h.replace('676','685').replace('重点复核 · 6 张','重点复核 · 15 张')
    h=patch(h,'<option value="change">','<option value="plants">新增盆栽 · 9 张</option><option value="target">盆栽指定目标</option><option value="edge">盆栽整图候选</option><option value="change">')
    t=patch(t,"(m==='change'&&r.change)","(m==='change'&&r.change)||(m==='plants'&&r.change==='plants')")
    t=patch(t,'const scope={',"const scope={target:'只核对指定框 · 不作负例',edge:'整图候选 · 暂不入训练',")
    t=patch(t,"if(r.change==='dense'||", """if(r.change==='plants'){
  el('reason').textContent=r.prompt;
  el('decision').options[1].textContent=r.role==='target'?'认可指定框':'认可整图候选';
 }else if(r.change==='dense'||""")
    t=patch(t,'six-review-dense.json','six-review-plants.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=base,pin=d['pin'],page=sha(page),training_approved=False,records=additions)

if __name__=='__main__':
    d,page,report=build()
    save(PAGE,page)
    save(OUT/'binding.json',canonical(report))
    print(report['page'])
    print(json.dumps(intake(d,list(map(Path,sys.argv[1:])))))

