"""Show statue review groups without changing any existing image or decision."""
import argparse,json
from pathlib import Path
import review_six_653 as old
from review_six_653 import ROOT,digest,require,legacy,r1,pinned
PAGE=ROOT/'six-review-654.html'
DEVPIN=old.ARCHIVE
CHECK='da54867a5169e0ed501270550a6d77f3a9b7563a3f1be358676b31ce46c999d4'
ARCHIVE=digest(('review-only:'+DEVPIN+':'+CHECK).encode())

def build():
    data,html=old.build()
    require(digest(html)=='78502234d895a588b71964d3565f15878ccb5e47960e8fa2ec0efe21fea0f904','653 template')
    audit=json.loads(pinned(Path('Reports/statue-scope-20261218/audit.json'),CHECK))
    m=audit['proposal']
    path=ROOT/'pack-20261218/65904514.jpg'
    pinned(path,m['image'])
    pinned(ROOT.parent/'statue-r1/ceramic-65904514.txt',m['label'])
    groups=dict(edge=[],multi=[],small=[],negative=[m['key']])
    rows={r['key']:r for r in data['rows']}
    for item in audit['records']:
        key='statue/'+Path(item['image']).stem
        r=rows[key]
        require(r['image']==item['imageSHA256'] and r['label']==item['labelSHA256'],key)
        pixels=[[name,list(map(round,coords))] for name,coords in r['gt']]
        require(pixels==[[{'S':'Statue','B':'BronzeBeast'}[c],xy] for c,xy in zip(item['name'],item['boxes'])],key)
        for group,wanted in [('edge',item['edge']),('multi',len(r['gt'])>1),('small',item['small']),('negative',not r['gt'])]:
            if wanted:groups[group].append(key)
    row=dict(key=m['key'],profile='statue',batch='ceramic',split='candidate',source=m['source'],url=path.resolve().as_uri(),
             size=m['size'],image=m['image'],label=m['label'],gt=[],pred=[],short=None,fp=0,fn=0)
    data.update(pin=ARCHIVE,previous=DEVPIN,base652=old.DEVPIN,statueGroups=groups,rows=[row]+data['rows'])
    data['notes'][m['key']]=dict(check=True,text='馆藏记录注明双犬为釉面陶瓷。请按材质规则检查是否保留为空标，若不确定请备注。尚未分集。')
    require(len({r['key'] for r in data['rows']})==654 and sum(len(r['gt']) for r in data['rows'])==771,'coverage')
    head,tail=html.decode().split('const data=',1)
    tail=tail[json.JSONDecoder().raw_decode(tail)[1]:]
    head=head.replace('652 + 1','652 + 2')
    tail=tail.replace("'pair',true,true","'pair'").replace("let entries=","""for(const [k,t] of Object.entries({edge:'贴边',multi:'多主体',small:'小目标',negative:'空标与候选'}))
 el('mode').add(new Option('雕像 · '+t,'statue-'+k,k==='negative',k==='negative'));
let entries=""").replace(" if(m==='pair')",""" if(m.startsWith('statue-'))list=data.rows.filter(r=>(!n||r.profile===n)&&data.statueGroups[m.slice(7)].includes(r.key));
 if(m==='pair')""")
    tail=tail.replace('!!data.previous&&v.pin===data.previous','[data.previous,data.base652].includes(v.pin)')
    tail=tail.replace("old&&r?.batch==='pair'","old&&(r?.batch==='ceramic'||v.pin===data.base652&&r?.batch==='pair')").replace('six-review-653.json','six-review-654.json')
    return data,(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def receive(data,page,paths):
    import tempfile
    with tempfile.TemporaryDirectory(dir=ROOT) as td:
        normalized=[]
        sources=[]
        for i,path in enumerate(paths):
            with path.open('rb') as f:raw=f.read(8000001)
            require(len(raw)<=8000000,'oversized receipt')
            sources.append(digest(raw))
            doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=legacy.unique)
            if isinstance(doc,dict) and doc.get('pin')==old.DEVPIN:
                require(isinstance(doc.get('entries'),dict) and 'bugs/'+old.KEY not in doc['entries'],'future pair')
                doc['pin']=DEVPIN
            target=Path(td)/str(i)
            target.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf8')
            normalized.append(target)
        mapped=dict(data,rows=[dict(r,batch='confusers' if r.get('batch')=='ceramic' else 'existing') for r in data['rows']])
        report=legacy.intake(mapped,normalized)
    report.update(page_sha256=digest(page),receipts=sources)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipts',nargs='*',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    data,page=build()
    if PAGE.exists():
        require(PAGE.read_bytes()==page,'local page mismatch')
    else:
        with PAGE.open('xb') as f:
            f.write(page)
    report=receive(data,page,args.receipts)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report['counts'],digest(page))



