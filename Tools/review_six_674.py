"""Bind local reviews to current six-profile images, boxes and diagnostic scope."""
import sys,json
from collections import Counter,defaultdict
from urllib.parse import urlsplit
from urllib.request import url2pathname
from check_six_r2 import check,EXTRA,PAGE as BASE
from assemble_six_r2 import DST,ROOT,CLASSES,ZipFile,Image,Path,sha,digest,require,lab,parse
from prepare_room_bunks import PROBE,save
from prepare_room_twins import SRC as TWINS,LOCK
from intake_six_review import unique,CHOICES

PAGE=ROOT/'six-review-674.html'
OUT=Path('Reports/six-review-674-20261218')
ROOM=ROOT/'room-review-102.html'
PINS={BASE:'6075d3ae242bf5504eab2d4d7f512171dab8983751969fdb5cd92f2ed3e674c4',
      DST:'50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be',
      ROOM:'babebb4d7b82142fbefa146f23136534862d2c32580b134584b4d0eaede65332',
      ROOT/'room-dev-bunks-20261218.zip':'560c8ef1d34cf60ffbd7b03bd08e103016d20d25c906928a11be70b046e46818',
      PROBE:'7486f34d9a743dc4869c5c73dd925b37e8756a16f423a59e37f23fde27112445',
      TWINS:LOCK,ROOT/'room-twins-20261218.zip':'2465c95c17c1a0840c8367bb2a5886981520d71b6b7d112d572b7d9bf28f2aec'}
def template(path):
    head,s=path.read_text(encoding='utf8').split('const data=',1)
    obj,n=json.JSONDecoder().raw_decode(s)
    return head,obj,s[n:]

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()

def build():
    for path,h in PINS.items():require(digest(path)==h,path)
    head,base,tail=template(BASE)
    room=template(ROOM)[1]
    rows={r['key']:r for r in base['rows']}
    with ZipFile(DST) as z:check(z,rows)
    for k in EXTRA:rows.pop(k)
    membership={base['pin']:sorted(rows),room['pin']:sorted(r['key'] for r in room['rows'])}
    for r in rows.values():
        r['role']='valid' if r['split']=='valid' else 'train'
        r['pred']=[]
        r['fp']=r['fn']=0
    with ZipFile(ROOT/'room-dev-bunks-20261218.zip') as z:
        for r in room['rows']:
            key=r['key']
            k='room/'+('valid' if r['split']=='valid' else 'train')+'/images/'+key.split('/')[1]+'.jpg'
            b=z.read(lab(k))
            require(r['label']==sha(b) and r['image']==sha(z.read(k)),key)
            require(parse(b,CLASSES['room'],r['size'])==[[c,list(map(round,box))] for c,box in r['gt']],key)
            if key in rows:
                require(all(rows[key][f]==r[f] for f in ['image','label','size']),key)
                continue
            require(r['split']=='candidate' and key.startswith('room/bunks-'),key)
            rows[key]=dict(r,role='added')
    require(len(rows)==659,'room additions')
    with ZipFile(ROOT/'room-twins-20261218.zip') as z:
        for source in [PROBE,TWINS]:
            for m in json.loads(source.read_bytes())['records']:
                profile=m.get('profile','room')
                key=profile+'/probe-'+str(m['id'])
                role='partial' if m.get('role')=='pair_only' else 'full'
                gt=[[CLASSES[profile][c] if isinstance(c,int) else c,box] for c,*box in m['boxes']]
                require(key not in rows and len(gt)>=2,key)
                if source==TWINS:
                    k='room/probe/images/commons-'+str(m['id'])+'.jpg'
                    require(sha(z.read(k))==m['sha256'] and parse(z.read(lab(k)),CLASSES[profile],m['size'])==gt,k)
                rows[key]=dict(profile=profile,key=key,gt=gt,image=m['sha256'],size=m['size'],source=m['author'],
                    url=Path(m['path']).resolve().as_uri(),split=role,role=role,pred=[],fn=0,fp=0,
                    label=sha(canonical([role,gt])))
    inventory=[]
    for r in rows.values():
        u=urlsplit(r['url'])
        require(u.scheme=='file' and not u.netloc,r['key'])
        p=Path(url2pathname(u.path))
        require(digest(p)==r['image'],p)
        with Image.open(p) as im:
            require(list(im.size)==r['size'],p)
            im.verify()
        w,h=r['size']
        for c,(x,y,X,Y) in r['gt']:
            require(c in CLASSES[r['profile']] and -.001<=x<X<=w+.001 and -.001<=y<Y<=h+.001,r['key'])
        inventory.append({k:r[k] for k in ['key','role','image','label']}|{'boxes':len(r['gt'])})
    require(len(rows)==len(set(r['image'] for r in inventory))==674,'duplicates')
    require(Counter(r['role'] for r in inventory)==dict(train=554,valid=96,added=9,partial=5,full=10),'roles')
    pin=sha(canonical(inventory))
    data=dict(pin=pin,rows=list(rows.values()),membership=membership,
              notes={k:v for k,v in base['notes'].items() if k in rows})
    return data,render(head,tail,data),inventory

def render(head,tail,data):
    head=head.replace('652 + 2','674').replace('训练图和新增候选仅显示标注。','')
    head=head[:head.index('<option value="errors">')]+"""<option value="pending">待复核</option><option value="all">全部照片</option>
<option value="train">训练侧</option><option value="valid">开发验证</option><option value="added">家具增量</option>
<option value="full">整图诊断</option><option value="partial">局部诊断</option>
<option value="fix">需修订</option><option value="unsure">有疑问</option><option value="ok">已确认</option>"""+head[head.index('</select>\n<select id="jump"'):]
    head=head.replace('<label class="pred">','<label class="pred" hidden>')
    tail=tail[:tail.index("el('mode').add")]+"""const scope={train:'训练侧',valid:'开发验证',added:'家具增量',full:'整图诊断 · 不入训练',partial:'局部诊断 · 只核对两个指定目标，不补其他框'};
"""+tail[tail.index('let entries='):]
    tail=tail[:tail.index(' list=data.rows.filter')]+""" list=data.rows.filter(r=>(!n||r.profile===n)&&(m==='all'||m===r.role||(entries[r.key]?.decision||'pending')===m));
"""+tail[tail.index(" el('jump').replaceChildren"):]
    tail=tail[:tail.index(" el('numbers').textContent=")]+""" el('numbers').textContent=scope[r.role]+' · '+r.gt.length+' 框';
 el('numbers').style.color=r.role==='partial'?'#ffd685':'#60f5d4';
"""+tail[tail.index(" for(const type of ['gt','pred'])"):]
    tail=tail.replace('six-review-654-room.json','six-review-674.json')
    tail=tail.replace('const old=v.pin===data.previous;',"""if(Object.keys(v).sort().join(',')!=='entries,pin'||typeof v.pin!=='string')throw Error();
 const old=Object.hasOwn(data.membership,v.pin);""")
    tail=tail.replace('old&&data.roomGroups.revised.includes(k)','old&&!data.membership[v.pin].includes(k)')
    return (head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def intake(data,files):
    rows={r['key']:r for r in data['rows']}
    entries={}
    for f in files:
        require(f.stat().st_size<=8000000,'receipt size')
        doc=json.loads(f.read_bytes().decode('utf-8-sig'),object_pairs_hook=unique)
        require(isinstance(doc,dict) and set(doc)=={'entries','pin'} and isinstance(doc['entries'],dict)
                and isinstance(doc['pin'],str),'receipt')
        allowed=rows if doc['pin']==data['pin'] else data['membership'].get(doc['pin'])
        require(allowed,'version')
        for k,e in doc['entries'].items():
            require(k in allowed and k in rows,k)
            r=rows[k]
            require(isinstance(e,dict) and set(e)=={'image','label','decision','note'} and
                    e['image']==r['image'] and e['label']==r['label'] and e['decision'] in CHOICES
                    and isinstance(e['note'],str) and entries.get(k,e)==e,k)
            entries[k]=e
    counts=defaultdict(Counter)
    for k,r in rows.items():
        counts[r['profile']+'/'+r['role']][entries.get(k,{}).get('decision') or 'missing']+=1
    return dict(counts=counts,receipts=[digest(f) for f in files],independent_review_verified=False)

if __name__=='__main__':
    data,page,inventory=build()
    report=intake(data,list(map(Path,sys.argv[1:])))
    save(PAGE,page)
    if len(sys.argv)==1:
        evidence=dict(pin=data['pin'],page=sha(page),rows=inventory,excluded=sorted(EXTRA),
                      inputs={p.as_posix():v for p,v in PINS.items()})
        save(OUT/'coverage.json',canonical(evidence)+b'\n')
    print(sha(page),data['pin'],sum(r['boxes'] for r in inventory))
    print(json.dumps(report,sort_keys=True))

