"""Review two proposed room corrections without modifying the pinned development archive."""
import json,sys
from pathlib import Path
from urllib.request import url2pathname
from urllib.parse import urlsplit
import review_six_654 as old
from review_six_654 import ROOT,digest,require,legacy,pinned
PAGE=ROOT/'six-review-654-room.html'
PIN='90dbd357050b219939decf42363e50546f17223d39866e281f1d45275f6a9283'
def build():
    html=pinned(old.PAGE,'12863ccc9c5a881b06cc6d31d8ea6915a7b8a1b334e7e913821fb97137bf1733')
    head,tail=html.decode().split('const data=',1)
    data,n=json.JSONDecoder().raw_decode(tail)
    tail=tail[n:]
    audit=json.loads(pinned(Path('Reports/room-scope-20261218/audit.json'),PIN))
    require(data['pin']==old.ARCHIVE,'previous')
    rows={r['key']:r for r in data['rows'] if r['profile']=='room'}
    groups=dict(revised=[],overlap=[],negative=[],dining=[])
    for item in audit['records']:
        key='room/'+item['key']
        r=rows.pop(key)
        require(all(r[k]==item[k] for k in ('size','image','label')),key)
        url=urlsplit(r['url'])
        require(url.scheme=='file' and not url.netloc,'url')
        pinned(Path(url2pathname(url.path)),r['image'])
        require([[c,*map(round,b)] for c,b in r['gt']]==item['boxes'],key)
        if item['index'] in audit['overlap']:groups['overlap'].append(key)
        if not r['gt']:groups['negative'].append(key)
        if r.get('batch')=='occlusion':groups['dining'].append(key)
        if 'proposal' not in item:continue
        require(r['split']=='train' and not r['pred'],key)
        prop=item['proposal']
        b=pinned(ROOT.parent/'room-r1'/(item['key']+'.txt'),prop['sha256'])
        require(b.decode().splitlines()==prop['yolo'],key)
        groups['revised'].append(key)
        r.update(gt=prop['gt'],label=prop['sha256'])
        note='右侧黑色单人椅原有两个框，候选保留一个。' if item['index']==1 else '圆桌左侧两张椅背分开标注，核对 A2、A3 的可见边界。'
        data['notes'][key]=dict(check=True,text=note)
    require(not rows and list(map(len,groups.values()))==[2,10,5,5],'coverage')
    data.update(pin=PIN,previous=old.ARCHIVE,roomGroups=groups)
    tail=tail.replace("k==='negative',k==='negative'","false,false").replace("let entries=","""for(const [k,t] of Object.entries({revised:'修订候选',overlap:'同类重叠',negative:'空标注',dining:'餐厅遮挡'}))
 el('mode').add(new Option('家具 · '+t,'room-'+k,k==='revised',k==='revised'));
let entries=""").replace(" if(m==='pair')",""" if(m.startsWith('room-'))list=data.rows.filter(r=>(!n||r.profile===n)&&data.roomGroups[m.slice(5)].includes(r.key));
 if(m==='pair')""")
    tail=tail.replace('[data.previous,data.base652].includes(v.pin)','v.pin===data.previous')
    tail=tail.replace("old&&(r?.batch==='ceramic'||v.pin===data.base652&&r?.batch==='pair')","old&&data.roomGroups.revised.includes(k)")
    tail=tail.replace('six-review-654.json','six-review-654-room.json')
    tail=tail.replace(" function add(tag,attrs)", " const placed=[]; function add(tag,attrs)")
    tail=tail.replace("   add('text',{x:Math.min(w-2*sz,x+2),y:Math.max(sz,Math.min(h-2,type==='gt'?y+sz:Y-3)),", """   const tx=Math.min(w-2*sz,x+2),base=Math.max(sz,Math.min(h-2,type==='gt'?y+sz:Y-3));
   let ty=base;
   for(let n=0;n<=placed.length*2;n++){
    const candidate=base+(n%2?1:-1)*Math.ceil(n/2)*1.3*sz;
    if(candidate>=sz&&candidate<h&&!placed.some(([a,b])=>Math.abs(tx-a)<2.2*sz&&Math.abs(candidate-b)<1.2*sz)){ty=candidate;break}
   }
   placed.push([tx,ty]);
   add('text',{x:tx,y:ty,""")
    return data,(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def receive(data,page,files):
    result=legacy.intake(data,files)
    for path in files:
        doc=json.loads(path.read_bytes().decode('utf-8-sig'))
        if doc['pin']==data['previous']:
            require(set(doc['entries']).isdisjoint(data['roomGroups']['revised']),'old room decision')
    result['page_sha256']=digest(page)
    return result

if __name__=='__main__':
    data,page=build()
    report=receive(data,page,list(map(Path,sys.argv[1:])))
    if not PAGE.exists():PAGE.write_bytes(page)
    require(PAGE.read_bytes()==page,'page drift')
    print(report['counts'],digest(page))
