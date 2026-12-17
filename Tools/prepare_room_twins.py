"""Pre-inference lock for additional twin bed development photos. No training."""
from audit_six_r2_groups import audit, tokens, perceptual, ImageOps, BASE
from assemble_six_r2 import CLASSES, ROOT, Path, json, digest, sha, require, Image, BytesIO, ZipFile, ZipInfo, parse
from prepare_room_bunks import SRC as BUNKS, PROBE, save
from PIL import ImageDraw
import html,re

SRC=Path('TrainingData/room-twins-20261218.json')
OUT=Path('Reports/room-twins-20261218')
ARCHIVE=ROOT/'room-twins-20261218.zip'
LOCK='068b6c9ce5acdbe8c33b9ec1517fcfa1b8f99b5901434b554ab66f6d19c24636'

def main():
    groups,ph=audit(include_index=True)
    for r in json.loads(BASE.read_bytes())['records']:
        for t in tokens(r,{}):groups[t].append(('active',r['id']))
    pool=ph['train']+ph['valid']
    pins={BUNKS:'9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0',
          PROBE:'7486f34d9a743dc4869c5c73dd925b37e8756a16f423a59e37f23fde27112445',SRC:LOCK}
    results=[]
    files={}
    for path,pin in pins.items():
        require(digest(path)==pin,path)
        doc=json.loads(path.read_bytes())
        for r in doc['records']:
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
            for t in ts:groups[t].append((path.name,k))
            ab=tuple(map(perceptual,variants))
            if path==SRC:
                d,nearest=min((min((a^b).bit_count() for a in ab for b in (x,y)),key) for key,x,y in pool)
                require(d>7,(k,d,nearest))
            pool.append((k,*ab))
            if path!=SRC:continue
            meta=Path(r['meta'])
            require(digest(meta)==r['meta_sha256'],k)
            page,=[p for p in json.loads(meta.read_bytes())['query']['pages'] if p['pageid']==r['id']]
            info=page['imageinfo'][0]
            ext=info['extmetadata']
            require(r['author']==html.unescape(re.sub('<[^>]*>','',ext['Artist']['value'])).strip(),k)
            require(page['title']==r['title'] and info['descriptionurl']==r['source_page'],k)
            require(info['thumburl'].split('?')[0]==r['url'],k)
            require(ext['LicenseUrl']['value']==r['license'] and re.match(r'https://creativecommons.org/licenses/by(-sa)?/[234]\.0(/|$)',r['license']),k)
            require(doc['classes']==CLASSES['room'] and sum(b[0]==2 for b in r['boxes'])==2,k)
            lines=[]
            for j,(c,x,y,X,Y) in enumerate(r['boxes']):
                require(0<=x<X<=w and 0<=y<Y<=h,k)
                lines.append('%d %.8f %.8f %.8f %.8f'%(c,(x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h))
                ImageDraw.Draw(im).rectangle((x,y,X-1,Y-1),outline=['cyan','magenta','orange'][j],width=2)
            im.save(ROOT/'room-twin-20261218'/(k+'.jpg'),quality=95)
            label=('\n'.join(lines)+'\n').encode()
            require(parse(label,doc['classes'],im.size)==[[doc['classes'][c],xy] for c,*xy in r['boxes']],k)
            files['room/probe/images/'+k+'.jpg']=raw
            files['room/probe/labels/'+k+'.txt']=label
            results.append(dict(key=k,distance=d,nearest=nearest,yolo=lines,labels=sha(label)))
    require(len(results)==8 and len(pool)==674,'coverage')
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for k,b in sorted(files.items()):
            info=ZipInfo(k)
            info.create_system=0
            z.writestr(info,b)
    save(ARCHIVE,buf.getvalue())
    with ZipFile(ARCHIVE) as z:
        require(len(z.namelist())==16 and all(z.read(k)==b for k,b in files.items()),'archive')
    lock=dict(pins={p.as_posix():h for p,h in pins.items()},archive=digest(ARCHIVE),records=results,
              comparisons=sum(range(666,674)),independent_review=False,training_approved=False)
    save(OUT/'lock.json',json.dumps(lock,indent=2,sort_keys=True).encode()+b'\n')
    print(lock['archive'],digest(OUT/'lock.json'),min(r['distance'] for r in results))

if __name__=='__main__':main()
