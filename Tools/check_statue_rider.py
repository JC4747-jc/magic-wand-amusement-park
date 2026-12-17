"""Build a separate development candidate. No modifications to active splits."""
import json, io, zipfile, html, re
from pathlib import Path
from PIL import Image
from statue_groups import records
from audit_statue_overlap import audit, sha, check

root=Path('.codex-tmp/yolo-training')
out=Path('Reports/statue-rider-20261218')
manifest=Path('TrainingData/statue-rider-20261218.json')
pin='8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0'
classes=['Statue','BronzeBeast']

def pack(path,items):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for key,data in sorted(items.items()):
            z.writestr(zipfile.ZipInfo(key),data)
    raw=buf.getvalue()
    if not path.exists():path.write_bytes(raw)
    check(path.read_bytes()==raw,str(path))
    return sha(raw)

def main():
    raw=manifest.read_bytes()
    check(sha(raw)==pin,'manifest')
    doc=json.loads(raw)
    meta=(root/'rider-20261218/meta.json').read_bytes()
    check(sha(meta)==doc['metadata_sha256'] and not doc['training_approved'],'catalog')
    pages={str(p['pageid']):p for p in json.loads(meta)['query']['pages']}
    extra=records()
    labels={}
    dev=root/'six-dev-20261218.zip'
    check(sha(dev.read_bytes())=='7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa','dev')
    with zipfile.ZipFile(dev) as z:
        candidate={k:z.read(k) for k in z.namelist() if k.startswith('statue/')}
    check(json.loads(candidate['statue/data.yaml'].decode().split('names: ')[1])==classes,'classes')
    for r in doc['records']:
        k=r['id']
        p=pages[k]
        i=p['imageinfo'][0]
        e=i['extmetadata']
        author=html.unescape(re.sub('<[^>]*>','',e['Artist']['value'])).strip()
        check(k not in extra and k not in doc['excluded'] and author and author==r['author']
              and i['descriptionurl']==r['source_page'] and p['title']==r['title']
              and i['thumburl'].split('?')[0]==r['url']
              and e['LicenseUrl']['value']==r['license']
              and r['license'] in ('https://creativecommons.org/licenses/by-sa/4.0','https://creativecommons.org/licenses/by/4.0'),k)
        image=Path(r['path']).read_bytes()
        im=Image.open(io.BytesIO(image))
        im.load()
        w,h=im.size
        check(sha(image)==r['sha256'] and [w,h]==r['size'] and im.getexif().get(274,1)==1,k)
        check([b[0] for b in r['boxes']]==classes,k)
        lines=[]
        for name,x,y,X,Y in r['boxes']:
            check(0<=x<X<=w and 0<=y<Y<=h,k)
            lines.append('%d %.8f %.8f %.8f %.8f\n'%(classes.index(name),(x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h))
        stem='statue/train/'
        img=stem+'images/rider-'+k+'.jpg'
        lab=stem+'labels/rider-'+k+'.txt'
        check(img not in candidate and lab not in candidate,k)
        candidate[img]=image
        candidate[lab]=labels[lab]=''.join(lines).encode()
        extra[k]=(r,r['boxes'])
    result=audit(extra)
    check(result['conflicts']==[['geo-5453542','geo-7189737','identity or source']] and len(labels)==10,'overlap')
    for split,n in [('train',89),('valid',20)]:
        prefix='statue/'+split+'/'
        images=[Path(key).stem for key in candidate if key.startswith(prefix+'images/')]
        labs=[Path(key).stem for key in candidate if key.startswith(prefix+'labels/')]
        check(len(images)==n and sorted(images)==sorted(labs),split)
    out.mkdir(exist_ok=True,parents=True)
    result['labels']=pack(out/'labels.zip',{**labels,manifest.name:raw,'statue/data.yaml':candidate['statue/data.yaml']})
    archive=root/'statue-rider-dev-20261218.zip'
    result['candidate']=pack(archive,candidate)
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None,'crc')
        for r in doc['records']:
            w,h=r['size']
            data=z.read('statue/train/labels/rider-'+r['id']+'.txt').splitlines()
            for line,box in zip(data,r['boxes'],strict=True):
                c,x,y,a,b=map(float,line.split())
                xyxy=[round(v) for v in ((x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h)]
                check([classes[int(c)],*xyxy]==box,r['id'])
    result.update(train=89,valid_unchanged=20,added=10,new_boxes=20,manifest=pin,runner=sha(Path(__file__).read_bytes()))
    (out/'audit.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['comparisons'],result['candidate'])

if __name__=='__main__':main()
