"""Non-destructive six-profile inventory. No test images, inferred approvals or new assignments."""
from review_distance import (PAGE,OUT,ROOT,template,pinned,sha,require,digest,save,canonical,
    guard_split,components,CLASSES,intake,Path,json,ZipFile)
from collect_germanica import guard
from collections import Counter,defaultdict
from urllib.request import url2pathname
from urllib.parse import urlsplit
from zipfile import ZipInfo
from PIL import Image
from io import BytesIO
import math,sys,re

report=Path('Reports/six-inventory-20261219')
pins={'page':'90a8b8d1bdfe8aa88da94918abb0053aa263bae9241d25826976f8b5c6f5079f',
    'groups':'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f'.lower(),
    'blind':'ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b',
    'dev':'3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31',
    'r2':'50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be'}
def compare(path,pin,rows):
    require(digest(path)==pin,path)
    absent=[]
    changed=[]
    with ZipFile(path) as z:
        for name in z.namelist():
            if '/images/' not in name:continue
            profile,split,_,filename=name.split('/')
            key=profile+'/'+Path(filename).stem
            if key not in rows:
                absent.append(key)
                continue
            r=rows[key]
            require(r['image']==sha(z.read(name)) and r['role']==split,key)
            raw=z.read(name.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
            if sha(raw) not in (r.get('annotation'),r['label']):changed.append(key)
            r.setdefault('history',{})[pin[:8]]=sha(raw)
    return dict(excluded=sorted(absent),changed=sorted(changed))

def encode(r):
    p=r['profile']
    w,h=r['size']
    lines=[]
    adjusted=0
    for c,b in r['gt']:
        x,y,X,Y=b
        require(all(math.isfinite(i) for i in b) and x<X and y<Y and
                min(x,y,w-X,h-Y)>=-0.00002,r['key'])
        clipped=[max(0,x),max(0,y),min(w,X),min(h,Y)]
        adjusted+=int(clipped!=b)
        x,y,X,Y=clipped
        require(x<X and y<Y,r['key'])
        # Integer grid keeps both edges in bounds on decimal round-trip.
        l,t,u,v=[round(q*10**10/n) for q,n in zip(clipped,[w,h,w,h])]
        require(l<u and t<v,r['key'])
        values=[(l+u)/2e10,(t+v)/2e10,(u-l)/1e10,(v-t)/1e10]
        lines.append(str(CLASSES[p].index(c))+''.join(f' {q:.11f}' for q in values)+'\n')
    require(len(lines)==len(set(lines)),r['key'])
    return ''.join(lines).encode(),adjusted

def verify(raw,r):
    w,h=r['size']
    for line,(c,b) in zip(raw.splitlines(),r['gt'],strict=True):
        a,x,y,u,v=line.split()
        require(int(a)==CLASSES[r['profile']].index(c),'class')
        x,y,u,v=map(float,[x,y,u,v])
        edges=[x-u/2,y-v/2,x+u/2,y+v/2]
        require(u>0 and v>0 and all(-1e-14<=q<=1+1e-14 for q in edges),'bounds')
        require(max(abs(q*n-old) for q,n,old in zip(edges,[w,h,w,h],b))<.000021,'coordinates')

def main(receipts):
    guard()
    require(digest(PAGE)==pins['page'],'page')
    d=template(PAGE)[1]
    doc=json.loads(pinned(OUT/'groups.json',pins['groups']))
    require(doc['page']==pins['page'] and doc['pin']==d['pin'] and not doc['approved'],'version')
    rows={r['key']:r for r in d['rows']}
    require(len(rows)==len(d['rows'])==757 and len(set(r['image'] for r in rows.values()))==754,'photos')
    require(components(d['rows'])==doc['components'],'sources')
    require(doc['splits']=={k:r['split'] for k,r in rows.items()},'splits')
    guard_split(doc,doc['splits'])
    queue=json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),pins['blind']))
    blind={r['hash'] for r in queue['mapping']}
    require(len(blind)==92 and not queue['approved'] and not blind.intersection(r['image'] for r in rows.values()),'queue')
    old=compare(ROOT/'six-dev-652-20261218.zip',pins['dev'],rows)
    r2=compare(ROOT/'six-dev-650-r2-20261218.zip',pins['r2'],rows)
    require(old['excluded']==['tree/f135a27fc2b4ae83','tree/geo-3091048'] and not r2['excluded'],'old scope')
    require(len(old['changed'])==6 and set(r2['changed'])=={k for k,r in rows.items() if r.get('change') in ('foot','bounds')},'delta')
    groups={k:g[0] for g in doc['components'] for k in g}
    result=intake(d,receipts)
    stats=defaultdict(Counter)
    boxes=defaultdict(Counter)
    records=[]
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for i,(k,r) in enumerate(sorted(rows.items())):
            if i%25==0:guard()
            p=r['profile']
            require(re.fullmatch(r'[a-z]+/[A-Za-z0-9_.-]+',k) and k.startswith(p+'/'),k)
            u=urlsplit(r['url'])
            require(u.scheme=='file' and not u.netloc,k)
            path=Path(url2pathname(u.path))
            b=pinned(path,r['image'])
            with Image.open(BytesIO(b)) as im:
                require(list(im.size)==r['size'] and im.getexif().get(274,1)==1,k)
                im.load()
            raw,n=encode(r)
            status='hold' if r.get('change')=='hold' else r['split']
            member=status+'/'+p+'/labels/'+k.split('/')[1]+'.txt'
            z.writestr(ZipInfo(member),raw)
            stats[p][status]+=1
            stats[p]['empty']+=int(not raw)
            stats[p]['rounded']+=n
            for c,_ in r['gt']:boxes[c][status]+=1
            records.append(dict(key=k,sourceGroup=groups[k],image=r['image'],reviewLabel=r['label'],
                split=r['split'],status=status,member=member,sha256=sha(raw),boxes=len(r['gt']),
                prior=r.get('history',{}),edgeRounding=n))
    with ZipFile(BytesIO(buf.getvalue())) as z:
        require(z.testzip() is None and len(set(z.namelist()))==len(records),'zip')
        for rec in records:
            raw=z.read(rec['member'])
            require(sha(raw)==rec['sha256'],'hash')
            verify(raw,rows[rec['key']])
    require(all(boxes[c]['train'] and boxes[c]['valid'] for cs in CLASSES.values() for c in cs),'coverage')
    require(sum(bool(r['prior']) for r in records)==650,'history')
    save(report/'labels.zip',buf.getvalue())
    save(report/'index.json',canonical(dict(approved=False,pins=pins,classes=CLASSES,labels=sha(buf.getvalue()),records=records)))
    summary=dict(approved=False,old=old,r2=r2,stats=stats,boxes=boxes,blindByProfile=Counter(
        x['key'].split('/')[0] for x in queue['mapping']),groups=len(doc['components']),review=result,
        index=digest(report/'index.json'))
    if not receipts:save(report/'summary.json',canonical(summary))
    print(json.dumps(summary if receipts else dict(stats=stats,boxes=boxes)))
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))

