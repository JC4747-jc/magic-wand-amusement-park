"""Prepare a local-only room training delta, excluding every diagnostic image."""
from audit_six_r2_groups import audit, tokens, perceptual, ImageOps, BASE
from assemble_six_r2 import CLASSES, ROOT, DST, Path, json, digest, sha, require, Image, BytesIO, ZipFile, ZipInfo, Counter
from score_six_boxes import iou
from PIL import ImageDraw
import re, html

SRC=Path('TrainingData/room-bunks-20261218.json')
PROBE=Path('TrainingData/overlap-stress-20261218.json')
OUT=Path('Reports/room-bunks-20261218/check.json')
ARCHIVE=ROOT/'room-bunks-20261218.zip'

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with path.open('xb') as f:f.write(data)
    require(path.read_bytes()==data,path)

def prepare():
    require(digest(SRC)=='9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0','delta')
    require(digest(PROBE)=='7486f34d9a743dc4869c5c73dd925b37e8756a16f423a59e37f23fde27112445','probe')
    doc=json.loads(SRC.read_bytes())
    names=doc['classes']
    require(names==CLASSES['room'],'class order')
    groups,ph=audit(include_index=True)
    for r in json.loads(BASE.read_bytes())['records']:
        for t in tokens(r,{}):groups[t].append(('active',r['id']))
    pool=ph['train']+ph['valid']
    view=ROOT/'room-bunks-review'
    view.mkdir(exist_ok=True)
    rows=[]
    counts=Counter()
    files={}
    for role,source in [('probe',json.loads(PROBE.read_bytes())['records']),('delta',doc['records'])]:
        for r in source:
            k='commons-'+str(r['id'])
            raw=Path(r['path']).read_bytes()
            require(sha(raw)==r['sha256'],k)
            im=Image.open(BytesIO(raw)).convert('RGB')
            w,h=im.size
            require([w,h]==r['size'],k)
            ts=tokens(dict(id=k,image_sha256=sha(raw)),r)
            variants=(im,ImageOps.mirror(im))
            ts.update('pixels:'+sha(p.tobytes()) for p in variants)
            require(not ts.intersection(groups),str(ts.intersection(groups)))
            for t in ts:groups[t].append((role,k))
            ab=tuple(map(perceptual,variants))
            if role=='probe':
                pool.append((k,*ab))
                continue
            d,nearest=min((min((a^b).bit_count() for a in ab for b in (x,y)),key) for key,x,y in pool)
            require(d>7,(k,d,nearest))
            pool.append((k,*ab))
            meta=Path(r['meta'])
            require(digest(meta)==r['meta_sha256'],k)
            page,=[p for p in json.loads(meta.read_bytes())['query']['pages'] if p['pageid']==r['id']]
            info=page['imageinfo'][0]
            ext=info['extmetadata']
            require(r['author']==html.unescape(re.sub('<[^>]*>','',ext['Artist']['value'])).strip(),k)
            require(page['title']==r['title'] and info['descriptionurl']==r['source_page'],k)
            require(info['thumburl'].split('?')[0]==r['url'],k)
            require(ext['LicenseUrl']['value']==r['license'] and re.match(r'https://creativecommons.org/licenses/by(-sa)?/[234]\.0(/|$)',r['license']),k)
            draw=ImageDraw.Draw(im)
            labels=[]
            decoded=[]
            for j,(c,x,y,X,Y) in enumerate(r['boxes']):
                require(0<=x<X<=w and 0<=y<Y<=h and 0<=c<len(names),k)
                line='%d %.7f %.7f %.7f %.7f'%(c,(x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
                u,v,s,t=map(float,line.split()[1:])
                box=[round(z) for z in ((u-s/2)*w,(v-t/2)*h,(u+s/2)*w,(v+t/2)*h)]
                require(box==[x,y,X,Y] and all(iou(box,b)<.9 for a,b in decoded if a==c),k)
                decoded.append((c,box))
                labels.append(line)
                counts[names[c]]+=1
                color=['cyan','orange','magenta','lime','yellow','red','white'][j%7]
                draw.rectangle((x,y,X-1,Y-1),outline=color,width=2)
                draw.text((x+1,y+1),str(c),fill=color,stroke_width=1,stroke_fill='black')
            im.save(view/f'{k}.jpg',quality=97)
            stem='bunks-'+str(r['id'])
            files[f'room/train/images/{stem}.jpg']=raw
            lab=('\n'.join(labels)+'\n').encode()
            files[f'room/train/labels/{stem}.txt']=lab
            rows.append(dict(id=k,nearest=nearest,distance=d,labels=labels,label_sha256=sha(lab)))
    require(len(rows)==9 and len(pool)==666,'coverage')
    files['room/sources/room-bunks.json']=SRC.read_bytes()
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for name,b in sorted(files.items()):
            info=ZipInfo(name)
            info.create_system=0
            z.writestr(info,b)
    save(ARCHIVE,buf.getvalue())
    with ZipFile(ARCHIVE) as z:
        require(len(z.namelist())==19 and all(z.read(k)==v for k,v in files.items()),'zip')
    return dict(records=rows,counts=counts,archive=digest(ARCHIVE),manifest=digest(SRC),parent=digest(DST),
                diagnostic=digest(PROBE),comparisons=sum(range(657,666)),training_approved=False,independent_review=False)

if __name__=='__main__':
    data=json.dumps(prepare(),sort_keys=True,indent=2).encode()+b'\n'
    save(OUT,data)
    print(sha(data))

