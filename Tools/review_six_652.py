"""Bind 652 local photos to development labels. Accept unchanged R1 decisions only."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
import intake_six_review as legacy
import review_six_r1 as r1
from review_six_r1 import digest, require

ARCHIVE='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
PAGE=r1.PAGE.with_name('six-review-652.html')
FIRST=['17573895','48371293']

def build():
    data,html=r1.build()
    require(digest(html)=='3a1126ee2e788f13866dc4d1e32b8353baf2036299d64bcf92e408b233e23214','R1 template')
    src=PAGE.parent/'six-dev-652-20261218.zip'
    with src.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==ARCHIVE,'652 archive')
    manifest=Path('TrainingData/plant-interior-20261218.json').read_bytes()
    require(digest(manifest)=='9e4c618e6b82287af34e63b74bcbaf929d83610d877271a71057dc0a54c0b4bc','manifest')
    added=[]
    with ZipFile(src) as z, ZipFile(PAGE.parent/'six-dev-644-r1-20261218.zip') as old:
        require(len(z.namelist())==len(z.NameToInfo)==1310 and not z.testzip(),'inventory')
        for k in old.namelist():
            require(z.read(k)==old.read(k),k)
        extra=set(z.namelist())-set(old.namelist())
        for m in json.loads(manifest)['records']:
            ident=m['id']
            name='interior-'+ident
            key='plant/'+name
            im='plant/train/images/'+name+'.jpg'
            target='plant/train/labels/'+name+'.txt'
            extra.remove(im)
            extra.remove(target)
            path=Path(m['path']).resolve()
            require(path.is_relative_to(PAGE.parent.resolve()) and
                    digest(path.read_bytes())==digest(z.read(im))==m['sha256'],key)
            with Image.open(path) as photo:
                require(list(photo.size)==m['size'],key)
                photo.verify()
            w,h=m['size']
            label=z.read(target)
            gt=[]
            sizes=[]
            for line,expected in zip(label.splitlines(),m['boxes'],strict=True):
                c,x,y,a,b=map(float,line.split())
                box=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
                require(c==0 and ['PottedPlant',*box]==expected,key)
                gt.append(['PottedPlant',box])
                sizes.append(min(a*w,b*h)*640/max(w,h))
            added.append(dict(key=key,profile='plant',batch='interior',split='candidate',
                              url=path.as_uri(),source=m['author'],size=m['size'],image=m['sha256'],
                              label=digest(label),gt=gt,short=min(sizes,default=None),pred=[],fp=0,fn=0))
            if ident in FIRST:
                data['notes'][key]=dict(check=True,text={
                    FIRST[0]:'请确认左侧座椅后和远窗角落的绿植是否分别有盆器，框是否贴合可见轮廓。',
                    FIRST[1]:'请确认左侧隔断后是否为独立盆栽，排除镜面反射或背景枝叶。'}[ident])
        require(not extra,'unmapped additions')
    added.sort(key=lambda r: (r['key'].split('-')[-1] not in FIRST,not r['gt']))
    data.update(previous=r1.ARCHIVE,pin=ARCHIVE,rows=added+data['rows'])
    require(len({r['key'] for r in data['rows']})==652 and
            sum(len(r['gt']) for r in data['rows'])==769,'coverage')
    head,tail=html.decode().split('const data=',1)
    tail=tail[json.JSONDecoder().raw_decode(tail)[1]:]
    head=head.replace('标注复核 R1','标注复核 · 652')
    tail=tail.replace("'priority',true,true","'priority'").replace('let entries=',"""
el('mode').add(new Option('室内盆栽增量','interior',true,true));
let entries=""").replace(" if(m==='priority')",""" if(m==='interior')list=data.rows.filter(r=>(!n||r.profile===n)&&r.batch==='interior');
 if(m==='priority')""")
    tail=tail.replace("old&&k==='tree/commons-34656434'","old&&r?.batch==='interior'")
    tail=tail.replace('six-review-r1.json','six-review-652.json')
    tail=tail.replace("if(!r||r.image", "if(!r||Object.keys(t).sort().join(',')!=='decision,image,label,note'||r.image")
    return data,(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def receive(data,page,paths):
    # The original intake reserves 'confusers' for the newest batch only.
    mapped=dict(data,rows=[dict(r,batch='confusers' if r.get('batch')=='interior' else 'existing')
                           for r in data['rows']])
    report=legacy.intake(mapped,paths)
    report['page_sha256']=digest(page)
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


