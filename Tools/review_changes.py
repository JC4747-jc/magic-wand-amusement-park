"""Build the 674-row review with a versioned chair proposal and a pet hold decision."""
from review_six_674 import (PAGE,template,canonical,save,sha,require,intake,CLASSES,
    parse,Path,json,urlsplit,url2pathname,digest,unique)
import sys

NEW=PAGE.with_name('six-review-changes.html')
OUT=Path('Reports/review-changes-20261218')
CHAIR='room/bunks-7535533'
PET='pet/e224f21344205091'
CHANGED={CHAIR,PET}

def read(path,pin):
    b=Path(path).read_bytes()
    require(sha(b)==pin,path)
    return json.loads(b,object_pairs_hook=unique)

def build():
    require(digest(PAGE)=='4814928bc8c34858aba1e5abb4c0491f55e46c0eefb0da4db81a55891c385682','base')
    h,d,t=template(PAGE)
    base=d['pin']
    rows={r['key']:r for r in d['rows']}
    require(len(rows)==len(d['rows'])==674,'inventory')
    for r in rows.values():
        u=urlsplit(r['url'])
        require(u.scheme=='file' and not u.netloc and digest(Path(url2pathname(u.path)))==r['image'],r['key'])
    root=Path('Reports/room-local-20261218')
    proposal=read(root/'candidate.json','99ceed8037214943da6b4fe9e0191369907421110e4c91712c6709a640a1f6d2')
    label=(root/'bunks-7535533.txt').read_bytes()
    c=rows[CHAIR]
    require(c['label']==proposal['previous_label'] and c['image']==proposal['image']
            and sha(label)==proposal['candidate_label'],'chair hashes')
    def boxes(name):
        return [[CLASSES['room'][i],b] for i,*b in proposal[name]]
    require([[k,list(map(round,b))] for k,b in c['gt']]==boxes('original')
            and parse(label,CLASSES['room'],c['size'])==boxes('candidate'),'coordinates')
    c.update(before=c['gt'],gt=boxes('candidate'),label=sha(label),change='chair')
    notes=read('Reports/pet-errors-20261218/notes.json','2bfbd98baff64b897e40aeb7a8040c7f77b47460bda3b571ade096e311d00f85')
    errors=read('Reports/pet-errors-20261218/errors.json',notes['errors'])
    n,=[x for x in notes['rows'] if x['hold']]
    e,=[x for x in errors['errors'] if x['id']==n['id']]
    p=rows[PET]
    require(n['id']==92 and n['key']==PET and e['image']==p['image'] and e['label']==p['label'],'pet hold')
    p.update(change='hold')
    for r in [c,p]:
        r['annotation']=r['label']
        r['label']=sha(canonical([r['change'],r['image'],r['annotation'],r['gt'],r.get('before')]))
    d['membership'][base]=sorted(rows)
    for pin,keys in d['membership'].items():
        d['membership'][pin]=sorted(set(keys)-CHANGED)
    pin=sha(canonical([base,[(k,rows[k]['label']) for k in sorted(CHANGED)]]))
    d['pin']=pin
    def patch(s,old,new):
        require(s.count(old)==1,old)
        return s.replace(old,new)
    h=patch(h,'<option value="pending">','<option value="change">重点复核 · 2 张</option><option value="pending">')
    h=patch(h,'</style>','#reason:not(:empty){min-height:3.2em}article{align-self:start}</style>')
    h=patch(h,'<div id="numbers">','''<div id="reason" style="color:#ffd685"></div>
<button id="compare" hidden></button><div id="numbers">''')
    h=patch(h,'标注复核 · 674</h1>','标注复核 · 674 张</h1>')
    t=patch(t,"m==='all'||","m==='all'||(m==='change'&&r.change)||")
    t=patch(t,"function draw(){","""let oldView=false;
el('compare').onclick=()=>{oldView=!oldView;el('gt').checked=true;draw(true)};
function draw(keep){
 if(keep!==true)oldView=false;
 el('compare').hidden=true;
 el('reason').textContent='';
 el('decision').options[1].textContent='标注正确';""")
    t=patch(t,' if(!r)return;',""" if(!r)return;
 if(r.change==='chair'){
  el('compare').hidden=false;
  el('compare').textContent=oldView?'返回候选框':'查看原框';
  el('reason').textContent=oldView?'原框仅供比较，返回候选框后可记录。':'候选框 · 请核对左侧、前景、右侧红椅 A2–A4。';
  el('decision').options[1].textContent='认可候选框';
  if(oldView){el('decision').disabled=el('note').disabled=true;el('decision').value=''}
 }else if(r.change==='hold'){
  el('reason').textContent='暂缓训练 · 桶旁黑猫保留。请检查左下角残缺主体，确认是否应隔离整张图。';
  el('decision').options[1].textContent='同意隔离整图';
 }""")
    t=patch(t,'r[type].forEach',"(oldView&&type==='gt'?r.before:r[type]).forEach")
    t=patch(t,"const color=type==='gt'?", "const color=oldView?'#ffb559':type==='gt'?")
    t=patch(t,"line.className=type","line.className=oldView?'pred':type")
    t=patch(t,"six-review-674.json","six-review-changes.json")
    t=patch(t,"文件不匹配或记录有冲突，未导入","版本或记录冲突，未导入。旧版重点图需重新复核，可用迁移工具保留其他记录。")
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,dict(base=base,pin=pin,page=sha(page),changed={r['key']:[r['annotation'],r['label']] for r in [c,p]})

def migrate(source,target):
    # Validate the whole receipt against its original schema before filtering.
    require(digest(PAGE)=='4814928bc8c34858aba1e5abb4c0491f55e46c0eefb0da4db81a55891c385682','base')
    base=template(PAGE)[1]
    raw=source.read_bytes()
    intake(base,[source])
    require(sha(raw)==digest(source),'source changed')
    doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
    omitted=sorted(CHANGED.intersection(doc['entries']))
    for k in omitted:del doc['entries'][k]
    save(target,canonical(doc))
    return omitted

if __name__=='__main__':
    d,page,report=build()
    save(NEW,page)
    save(OUT/'binding.json',canonical(report))
    args=sys.argv[1:]
    if args[:1]==['--migrate']:
        src,dst=map(Path,args[1:])
        print('Review again:',migrate(src,dst))
        args=[str(dst)]
    print(NEW,report['page'])
    print(json.dumps(intake(d,list(map(Path,args))),sort_keys=True))

