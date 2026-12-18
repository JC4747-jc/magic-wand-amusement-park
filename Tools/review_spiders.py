"""Rejoin the unassigned pair and review shadow ambiguity without relabelling training data."""
from review_dining import (PAGE as BASE,ROOT,template,canonical,save,sha,require,intake,
    CLASSES,parse,Path,json,urlsplit,url2pathname,digest)
import sys
PAGE=ROOT/'six-review-spiders.html'
OUT=Path('Reports/review-spiders-20261218')
SHADOW='bugs/inat-photo-761659287'
PAIR='bugs/inat-photo-747009561'

def build():
    require(digest(BASE)=='9354b0d10f69e46feef025fc928ba0b7f8e405b93b1f52d6da77ec181421bbcc','base')
    h,d,t=template(BASE)
    prior=d['pin']
    d['membership'][prior]=sorted(x['key'] for x in d['rows'])
    for keys in d['membership'].values():
        if SHADOW in keys:keys.remove(SHADOW)
    old=ROOT/'six-review-653.html'
    require(digest(old)=='78502234d895a588b71964d3565f15878ccb5e47960e8fa2ec0efe21fea0f904','legacy')
    pair,=[r for r in template(old)[1]['rows'] if r['key']==PAIR]
    pair_report=Path('Reports/bugs-pair-20261218/comparison.json')
    require(digest(pair_report)=='fcc44f00beac3442a289537f00ec72183a25f73efafde82ea7bcefef8bd481f9','pair')
    src=json.loads(pair_report.read_bytes())
    raw=Path('Reports/bugs-scope-20261218/inat-photo-747009561.proposed.txt').read_bytes()
    require(pair['image']==src['frame'] and pair['label']==src['label']==sha(raw) and
            parse(raw,CLASSES['bugs'],pair['size'])==pair['gt'] and len(pair['gt'])==2,PAIR)
    pair.update(role='pair',change='spiders',prompt='上下两只分别检查足端。交叠处不要合为一框，难以判断请备注。未分组，不计入训练或验证。')
    shadow,=[r for r in d['rows'] if r['key']==SHADOW]
    lineage=Path('.codex-tmp/bugs-lineage/lineage.json')
    require(digest(lineage)=='1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec','lineage')
    entry,=[x for x in json.loads(lineage.read_bytes())['records'] if 'bugs/'+x['key']==SHADOW]
    original=ROOT/'bugs-inat-training-context-20261123/images/inat-photo-761659287.jpg'
    require(entry['original']==digest(original) and all(shadow[k]==entry[k] for k in ('image','label','split')),SHADOW)
    shadow.update(change='spiders',prompt='初审 117 · 请分辨右下投影和真实足端。暂留原框，若看不清请选择不确定并备注。',original=original.resolve().as_uri())
    d['rows'].append(pair)
    focus=[]
    for r in d['rows']:
        if r['profile']!='bugs' or not r['gt'] or (r['short']>=48 and r['key']!=PAIR):continue
        p=Path(url2pathname(urlsplit(r['url']).path))
        require(digest(p)==r['image'] and r['size']==[640,480],r['key'])
        coords=[a[-1] for a in r['gt']]
        x,y,X,Y=[f(a[i] for a in coords) for i,f in enumerate((min,min,max,max))]
        pad=30
        r['zoom']=[round(x-pad),round(y-pad),round(X-x+2*pad),round(Y-y+2*pad)]
        if r['key']!=PAIR:
            require(r['split']=='train' and len(coords)==1,r['key'])
        focus.append(dict(key=r['key'],image=r['image'],zoom=r['zoom']))
    require(len(focus)==11 and len({r['image'] for r in d['rows']})==len(d['rows'])==686,'scope')
    for r in [pair,shadow]:
        r['annotation']=r['label']
        r['label']=sha(canonical([r['key'],r['annotation'],r['image'],r['gt'],r['prompt']]))
    d['pin']=sha(canonical([prior,focus,pair['label'],shadow['label']]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=h.replace('685','686').replace('重点复核 · 18 张','重点复核 · 20 张')
    h=patch(h,'<option value="dining">','<option value="spiders">蜘蛛复核 · 2 张</option><option value="tiny">虫类小目标 · 10 张</option><option value="dining">')
    h=patch(h,'<button id="compare"',"""<button id="zoom" hidden>放大目标</button>
<a id="original" style="color:#80e4ff" target="_blank" rel="noopener" hidden>打开拍摄原图</a>
<button id="compare" """)
    t=patch(t,"(m==='change'&&r.change)","(m==='change'&&r.change)||(m==='spiders'&&r.change==='spiders')||(m==='tiny'&&r.zoom&&r.role!=='pair')")
    t=patch(t,'const scope={',"const scope={pair:'双蜘蛛 · 未分组',")
    t=patch(t,"if(r.change==='plants'){","""if(r.change==='spiders'){
  el('reason').textContent=r.prompt;
  el('decision').options[1].textContent=r.role==='pair'?'认可双框候选':'认可原框';
 }else if(r.change==='plants'){""")
    t=patch(t,"view.setAttribute('viewBox',[0,0,w,h].join(' '));","""const z=el('zoom'),orig=el('original');
 z.hidden=!r.zoom;orig.hidden=!r.original;orig.href=r.original||'';
 if(z.dataset.key!==r.key){z.dataset.key=r.key;z.dataset.on='0'}
 const enlarged=r.zoom&&z.dataset.on==='1';
 z.textContent=enlarged?'显示全图':'放大目标';
 z.onclick=()=>{z.dataset.on=enlarged?'0':'1';draw(true)};
 view.setAttribute('viewBox',(enlarged?r.zoom:[0,0,w,h]).join(' '));""")
    t=patch(t,"sz=Math.max(w,h)*.027","sz=(enlarged?Math.max(...r.zoom.slice(2)):Math.max(w,h))*.027")
    t=patch(t,'six-review-dining.json','six-review-spiders.json')
    t=patch(t,"progress();const r=list[idx];","progress();el('zoom').hidden=el('original').hidden=true;const r=list[idx];")
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=prior,pin=d['pin'],page=sha(page),training_approved=False,
        focus=focus,original=entry['original'],records=[{k:r[k] for k in
        ('key','split','label','annotation','image','gt','prompt')} for r in [shadow,pair]])

def migrate(src,dst,d):
    raw=src.read_bytes()
    intake(template(BASE)[1],[src])
    require(sha(raw)==digest(src) and not dst.exists(),'unsafe migration')
    doc=json.loads(raw.decode('utf-8-sig'))
    doc['entries'].pop(SHADOW,None)
    with dst.open('xb') as f:f.write(canonical(doc))
    return intake(d,[dst])

if __name__=='__main__':
    d,page,doc=build()
    save(PAGE,page)
    save(OUT/'binding.json',canonical(doc))
    if sys.argv[1:2]==['--migrate']:
        result=migrate(Path(sys.argv[2]),Path(sys.argv[3]),d)
    else:result=intake(d,list(map(Path,sys.argv[1:])))
    print(doc['page'],result['counts']['bugs/pair'])
