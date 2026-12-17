"""Reconcile six development audits. Never use the frozen splits or overwrite the parent."""
import hashlib, json, tempfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from collections import Counter
from PIL import Image
from io import BytesIO

ROOT=Path('.codex-tmp/yolo-training')
SRC=ROOT/'six-dev-652-20261218.zip'
DST=ROOT/'six-dev-650-r2-20261218.zip'
REPORT=Path('Reports/six-r2-20261218/manifest.json')
SOURCE='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
PINS={
    "Reports/plant-r1-20261218/evidence.json": "e689938adc8fa2cded7301b63f0f07a0efd62a159c9971438214d272fd25bdbb",
    "Reports/tree-scope-20261218/audit.json": "a20da5609b45c09bc8d7357bc40823761d028b1f3b7cb62cf723619b96fc5a34",
    "Reports/bugs-scope-20261218/audit.json": "972d260526b88084c7f70e16553d30932c6892b1973267b3613be469984c1116",
    "Reports/statue-scope-20261218/audit.json": "da54867a5169e0ed501270550a6d77f3a9b7563a3f1be358676b31ce46c999d4",
    "Reports/room-scope-20261218/audit.json": "90dbd357050b219939decf42363e50546f17223d39866e281f1d45275f6a9283",
    "Reports/pet-scope-20261218/audit.json": "ffd48d1ecc0ac127af52214889634a2c5c455088231ddd18408b8dad9dd6a2ca",
    "TrainingData/plant-interior-20261218.json": "9e4c618e6b82287af34e63b74bcbaf929d83610d877271a71057dc0a54c0b4bc"
}
CLASSES={'plant':['PottedPlant'],'bugs':['Cockroach','Spider'],'room':['chair','couch','bed','dining table'],
         'statue':['Statue','BronzeBeast'],'tree':['Tree'],'pet':['Cat','Dog']}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok,key):
    if not ok:raise ValueError(key)

def lab(k):
    return k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'

def sources(keys):
    docs=[]
    for path,pin in PINS.items():
        b=Path(path).read_bytes()
        require(sha(b)==pin,path)
        docs.append(json.loads(b))
    plant,tree,bugs,statue,room,pet,extra=docs
    rows=plant['records']+tree['sourceRows']+bugs['rows']+statue['records']
    index={r['image']:r for r in rows}
    lookup={k.rsplit('.',1)[0]:k for k in keys}
    for profile,doc in [('room',room),('pet',pet)]:
        for r in doc['records']:
            k=lookup[profile+'/'+r['split']+'/images/'+r['key']]
            index[k]=dict(imageSHA256=r['image'],labelSHA256=r['label'],size=r['size'],
                          boxes=[b[1:] for b in r['boxes']],proposal=r.get('proposal'))
    for r in extra['records']:
        k='plant/train/images/interior-'+r['id']+'.jpg'
        require(r['profile']=='plant' and all(b[0]=='PottedPlant' for b in r['boxes']),k)
        index[k]=dict(imageSHA256=r['sha256'],size=r['size'],boxes=[b[1:] for b in r['boxes']])
    require(set(index)==set(keys) and len(index)==652,'audit coverage')
    return index

def parse(b,names,size):
    w,h=size
    boxes=[]
    for line in b.decode().splitlines():
        c,x,y,a,d=map(float,line.split())
        l,t,u,v=x-a/2,y-d/2,x+a/2,y+d/2
        require(c in range(len(names)) and -1e-6<=l<u<=1.000001 and -1e-6<=t<v<=1.000001,line)
        xy=[round(l*w),round(t*h),round(u*w),round(v*h)]
        require(xy[0]<xy[2] and xy[1]<xy[3],line)
        boxes.append([names[int(c)],xy])
    return boxes

def plan(z):
    keys=sorted(k for k in z.namelist() if '/images/' in k)
    index=sources(keys)
    expected=set(keys)|set(map(lab,keys))|{p+'/data.yaml' for p in CLASSES}
    require(len(expected)==len(z.namelist())==1310 and expected==set(z.namelist()),'members')
    for profile,classes in CLASSES.items():
        require(z.read(profile+'/data.yaml').decode()=='train: train/images\nval: valid/images\nnames: '+json.dumps(classes)+'\n',profile)
    held,patch,stats,plants,seen={},{},{},[],{}
    for k,r in index.items():
        p,s,_,_=k.split('/')
        require(s in ('train','valid'),k)
        raw=z.read(k)
        b=z.read(lab(k))
        require(sha(raw)==r['imageSHA256'] and sha(b)==r.get('labelSHA256',sha(b)),k)
        with Image.open(BytesIO(raw)) as im:
            require(list(im.size)==r['size'],k)
        require(seen.setdefault(sha(raw),s)==s,'split overlap '+k)
        boxes=parse(b,CLASSES[p],r['size'])
        require([a for _,a in boxes]==r['boxes'],k)
        if p=='plant':
            short=[round(min(u-l,v-t)*640/max(r['size']),2) for _,(l,t,u,v) in boxes]
            plants.append(dict(path=k,image=sha(raw),label=sha(b),boxes=r['boxes'],short640=short))
        if r.get('hold'):
            require(p=='tree' and s=='train',k)
            held[k]=r['hold']
            continue
        if r.get('proposal'):
            prop=r['proposal']
            require(p=='room' and s=='train' and prop['path']==lab(k),k)
            b=('\n'.join(prop['yolo'])+'\n').encode()
            boxes=parse(b,CLASSES[p],r['size'])
            require(sha(b)==prop['sha256'] and boxes==prop['gt'],k)
            patch[lab(k)]=b
        st=stats.setdefault(p,{}).setdefault(s,Counter())
        st.update(images=1,boxes=len(boxes),empty=int(not boxes))
        st.update(c for c,_ in boxes)
    require(len(held)==len(patch)==2,'delta')
    return expected-set(held)-set(map(lab,held)),patch,held,stats,plants

def verify(z,src,keys,patch):
    require(len(z.namelist())==len(keys)==1306 and set(z.namelist())==keys,'output members')
    for k in sorted(keys):
        require(z.read(k)==(patch[k] if k in patch else src.read(k)),k)

def main():
    require(digest(SRC)==SOURCE,'source')
    with ZipFile(SRC) as src:
        keys,patch,held,stats,plants=plan(src)
        if not DST.exists():
            with tempfile.TemporaryDirectory(dir=ROOT) as td:
                tmp=Path(td)/DST.name
                with ZipFile(tmp,'w') as z:
                    for k in sorted(keys):
                        info=ZipInfo(k)
                        info.create_system=0
                        z.writestr(info,patch[k] if k in patch else src.read(k))
                with ZipFile(tmp) as z:verify(z,src,keys,patch)
                tmp.rename(DST)
        with ZipFile(DST) as z:verify(z,src,keys,patch)
    report=dict(source=SOURCE,pins=PINS,sha256=digest(DST),stats=stats,held=held,
                changed={k:sha(b) for k,b in patch.items()},plants=plants,
                independent_review=False,training_approved=False)
    body=json.dumps(report,sort_keys=True,indent=2).encode()+b'\n'
    REPORT.parent.mkdir(exist_ok=True)
    if not REPORT.exists():
        with REPORT.open('xb') as f:f.write(body)
    require(REPORT.read_bytes()==body,'manifest drift')
    print(report['sha256'],sha(body))
    for split in ['train','valid']:
        print(split,sum((v[split] for v in stats.values()),Counter()),stats['plant'][split])

if __name__=='__main__':main()
