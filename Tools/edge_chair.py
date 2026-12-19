from wood_collect import (pool,root,Path,pinned,json,require,identities,tags,source,classes,defaultdict,pins,
                          re,guard,Image,BytesIO,save,sha,canonical,time,sys)
from open_six_intake import download
from subprocess import SubprocessError
dest=root/'edge-chair-20261219'
pair='24146f981f0b4242215d313c0bed04ae2ab7437e470f73322b4c404d880d88bc'
wood='fe409106ee1ec7656bcbed97d3a0f0ba46b6950cbe5cdf2e3fecf229638561eb'

def history():
    _,seen,skip=pool()
    for r in json.loads(pinned(Path('Reports/wood-20261219/binding.json'),wood))['records']:
        s=r['source']
        seen.update(identities(s) if 'account' in s else tags(s))
        skip.add(r['sha256'])
    for r in json.loads(pinned(Path('Reports/table-pair-20261219/binding.json'),pair))['records']:
        seen.update(identities(r['source']))
        skip.add(r['sha256'])
    return seen,skip

def candidates():
    seen,skip=history()
    classes_all=classes[:4]+['/m/078n6m','/m/04bcr3','/m/04brg2']
    blocked={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    blocked.update(p.stem for p in root.glob('*/*.jpg') if p.parent!=dest)
    labels=defaultdict(list)
    for i,r in enumerate(source('boxes')):
        k,_,label,conf=r[:4]
        if label=='/m/01g317':blocked.add(k)
        if label not in classes_all:continue
        if conf!='1' or '1' in r[10:]:blocked.add(k)
        labels[k].append([classes_all.index(label),i,*map(float,r[4:8])])
    for r in source('images'):
        k,subset,_,page,lic,account,name=r[:7]
        if k in blocked or subset!='validation' or r[-1]!='0.0':continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        if not any(b[0] in (0,1) for b in labels.get(k,[])):continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        t=dict(id=k,profile='room',author=name,page=page,license=lic,account=account,boxes=labels[k],
               url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')
        if not identities(t)&seen:yield t

ids=["ee47ccab89a75d0d","cfbec9a293d2ee73","48a4f8356d194373","d062647d2587e3a0","e3d9a16b0b22bb6f","fff50186c03c8474","9676935a510cd518","450ec03ca23c48ee","2830555fb925b7cd","09e617d9d3120b32","cba9d69e6a1b1687","2ddc8a002b4183e1","1f2fa43cd79182ba","d03a9e6293d18e28","4ad6955cadc6eafa"]

def shortlist():
    seen,_=history()
    groups=defaultdict(list)
    for t in candidates():
        boxes=t['boxes']
        if len(boxes)>7:continue
        chair=[(min(x,y,1-X,1-Y), (X-x)*(Y-y)) for c,_,x,X,y,Y in boxes if c==0]
        edge=any(a<=.004 and b>=.04 for a,b in chair)
        full=any(a>.02 and b>=.04 for a,b in chair)
        couch=any(b[0]==1 for b in boxes)
        if not (edge or full or couch):continue
        group='mixed' if couch and chair else 'edge' if edge else 'full' if full else 'couch'
        if identities(t)&seen:continue
        seen.update(identities(t))
        groups[group].append(t['id'])
    return groups

def collect(fetch=False):
    seen,skip=history()
    options={t['id']:t for t in candidates()}
    records=[]
    for i in ids:
        guard()
        t=options[i]
        require(not identities(t)&seen,i)
        seen.update(identities(t))
        f=dest/(i+'.jpg')
        if f.exists():raw=f.read_bytes()
        elif fetch:
            time.sleep(1)
            try:raw=download(t['url'],2*1024**2)
            except SubprocessError as e:
                print(i,str(e)[:90])
                if b'429' in (getattr(e,'stderr',None) or b''):break
                continue
        else:continue
        require(sha(raw) not in skip and 'sha:'+sha(raw) not in seen,i)
        with Image.open(BytesIO(raw)) as im:
            require(im.format=='JPEG' and max(im.size)<=2048 and im.getexif().get(274,1)==1,i)
            im.load()
            save(f,raw)
            records.append(dict(source=t,sha256=sha(raw),size=list(im.size),bytes=len(raw)))
            if fetch:print(i,im.size,len(raw))
    return records
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])


