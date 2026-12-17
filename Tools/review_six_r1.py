"""Refresh the local queue from pinned R1. No review decisions are inferred."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import intake_six_review as legacy
from intake_six_review import require

ARCHIVE = 'fda3e76d53f1b3e520af30628916414bcd571d75f00bc9053c42033d21d226cd'
TREE = 'tree/commons-34656434'
PAGE = legacy.PAGE.with_name('six-review-644-r1.html')
BASE = '548e00de2d384508e8cc54fb931100efe554a199eb7e9477bef906b7cf8f6734'

def digest(raw):
    return sha256(raw).hexdigest()

def build():
    data = legacy.queue()
    require(data['pin']==BASE, 'old pin')
    src = PAGE.parent/'six-dev-644-r1-20261218.zip'
    require(src.stat().st_size==72500337 and digest(src.read_bytes())==ARCHIVE, 'R1 changed')
    seen, changes, count = set(), [], 0
    with ZipFile(src) as z:
        for r in data['rows']:
            key = r['key']
            scene, name = key.split('/')
            split = 'valid' if r['split']=='valid' else 'train'
            stem = scene+'/'+split+'/'
            require(scene==r['profile'] and stem+name not in seen, key)
            seen.add(stem+name)
            image, = [stem+'images/'+name+ext for ext in ('.jpg','.png')
                      if stem+'images/'+name+ext in z.NameToInfo]
            require(digest(z.read(image))==r['image'], key)
            label = z.read(stem+'labels/'+name+'.txt')
            names = json.loads(z.read(scene+'/data.yaml').decode().split('names: ')[1])
            if digest(label)!=r['label']:
                changes.append(key)
                require(key==TREE and len(r['pred'])==1 and r['fp']==r['fn']==0, key)
                r.update(label=digest(label),fn=1)
                data['notes'][key] = dict(check=True,text='请核对前景和右岸远景的树冠、树干及落地点。')
            w,h = r['size']
            r['gt'] = []
            r['short'] = None
            for line in label.splitlines():
                c,*coords = line.split()
                x,y,a,b = map(float,coords)
                box = [(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]
                r['gt'].append([names[int(c)],box])
                short = min(a*w,b*h)*640/max(w,h)
                if r['short'] is None or short<r['short']:
                    r['short'] = short
                count += 1
    require(len(seen)==644 and count==759 and changes==[TREE], 'queue coverage')
    data.update(previous=BASE,pin=ARCHIVE)
    data['rows'].sort(key=lambda r:(r['key']!=TREE,r['short'] or 999))
    head, tail = legacy.PAGE.read_text(encoding='utf8').split('const data=',1)
    tail = tail[json.JSONDecoder().raw_decode(tail)[1]:]
    head = head.replace('标注复核','标注复核 R1').replace('id="pred" checked','id="pred"')
    tail = tail.replace("'confusers',true,true","'confusers'").replace('let entries=',"""
el('mode').add(new Option('R1 修订与小目标','priority',true,true));
let entries=""")
    tail = tail.replace(" if(m==='check')",""" if(m==='priority')list=data.rows.filter(r=>(!n||r.profile===n)&&(r.key==='tree/commons-34656434'||r.short!==null&&r.short<24));
 if(m==='check')""")
    tail = tail.replace("if(old&&r?.batch==='confusers')throw Error();",
                        "if(old&&k==='tree/commons-34656434')throw Error();")
    tail = tail.replace("r.split==='valid'?", "r.split==='valid'&&!el('pred').checked?'　验证':r.split==='valid'?")
    tail = tail.replace("a.download='six-review.json'", "a.download='six-review-r1.json'")
    page = (head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()
    return data,page

def receive(data,page,paths):
    for path in paths:
        require(path.stat().st_size<=8000000,'receipt size')
        doc=json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=legacy.unique)
        require(isinstance(doc,dict) and isinstance(doc.get('entries'),dict),'receipt format')
        require(doc.get('pin')!=BASE or TREE not in doc['entries'],'tree requires R1 review')
    # Confusers already existed in the immediately preceding 644-row release.
    clean = dict(data,rows=[dict(row,batch='existing') for row in data['rows']])
    result = legacy.intake(clean,paths)
    result['page_sha256']=digest(page)
    return result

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

