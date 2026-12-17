"""Development-only target pairs. Never export partial frames as training data."""
from audit_six_r2_groups import audit,tokens,perceptual,ImageOps,BASE
from assemble_six_r2 import CLASSES,Path,json,digest,sha,require,Image
from score_six_boxes import iou
from PIL import ImageDraw

SRC=Path('TrainingData/overlap-stress-20261218.json')
OUT=Path('Reports/overlap-stress-20261218/check.json')
def check():
    require(digest(SRC)=='7486f34d9a743dc4869c5c73dd925b37e8756a16f423a59e37f23fde27112445','manifest')
    groups,ph=audit(include_index=True)
    for r in json.loads(BASE.read_bytes())['records']:
        for t in tokens(r,{}):groups[t].append(('active',r['id']))
    pool=ph['train']+ph['valid']
    view=Path('.codex-tmp/stress-r2')
    view.mkdir(exist_ok=True,parents=True)
    results=[]
    for i,r in enumerate(json.loads(SRC.read_bytes())['records']):
        k='commons-'+str(r['id'])
        meta=Path(r['meta'])
        require(digest(meta)==r['meta_sha256'],k)
        m,=[v for v in json.loads(meta.read_bytes())['records'] if v['id']==r['id']]
        require(all(m[a]==r[a] for a in ('author','title','source_page','license','url','path','size','sha256')),k)
        require(digest(Path(r['path']))==r['sha256'],k)
        im=Image.open(r['path']).convert('RGB')
        w,h=im.size
        require([w,h]==r['size'],k)
        ts=tokens(dict(id=k,image_sha256=r['sha256']),m)
        variants=(im,ImageOps.mirror(im))
        ts.update('pixels:'+sha(p.tobytes()) for p in variants)
        require(not ts.intersection(groups),str(ts.intersection(groups)))
        for t in ts:groups[t].append(('probe',k))
        ab=tuple(map(perceptual,variants))
        d,nearest=min((min((a^b).bit_count() for a in ab for b in (x,y)),key) for key,x,y in pool)
        require(d>7,(k,d,nearest))
        pool.append((k,*ab))
        labels=[]
        draw=ImageDraw.Draw(im)
        a,b=r['boxes']
        require(a[0]==b[0] and a!=b,k)
        for (name,x,y,X,Y),color in zip((a,b),('cyan','magenta')):
            require(0<=x<X<=w and 0<=y<Y<=h,k)
            code=CLASSES[r['profile']].index(name)
            draw.rectangle((x,y,X-1,Y-1),outline=color,width=3)
            if r['role']=='full':
                require(name=='bed',k)
                line='%d %.7f %.7f %.7f %.7f'%(code,(x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
                u,v,s,t=map(float,line.split()[1:])
                require(iou([x,y,X,Y],[(u-s/2)*w,(v-t/2)*h,(u+s/2)*w,(v+t/2)*h])>.99999,k)
                labels.append(line)
        im.thumbnail((430,390))
        im.save(view/f'pair{i}.jpg',quality=95)
        results.append(dict(id=k,nearest=nearest,distance=d,role=r['role'],pair_iou=iou(a[1:],b[1:]),full_labels=labels))
    return dict(manifest=digest(SRC),records=results,comparisons=sum(range(650,len(pool))),
                independent_review=False,training_approved=False,locked_pixels_read=False)

if __name__=='__main__':
    data=json.dumps(check(),sort_keys=True,indent=2).encode()+b'\n'
    OUT.parent.mkdir(exist_ok=True)
    if not OUT.exists():
        with OUT.open('xb') as f:f.write(data)
    require(OUT.read_bytes()==data,'report drift')
    print(sha(data))

