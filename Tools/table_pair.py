from wood_collect import (pool,root,Path,pinned,json,require,identities,tags,source,classes,defaultdict,pins,
                          re,guard,Image,BytesIO,save,sha,canonical,time,sys)
from open_six_intake import download
from subprocess import SubprocessError
dest=root/'table-pair-20261219'
wood='fe409106ee1ec7656bcbed97d3a0f0ba46b6950cbe5cdf2e3fecf229638561eb'

def history():
    _,seen,skip=pool()
    for r in json.loads(pinned(Path('Reports/wood-20261219/binding.json'),wood))['records']:
        s=r['source']
        seen.update(identities(s) if 'account' in s else tags(s))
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
        if not any(b[0] in (3,4,5) for b in labels.get(k,[])):continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        t=dict(id=k,profile='room',author=name,page=page,license=lic,account=account,boxes=labels[k],
               url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')
        if not identities(t)&seen:yield t

ids=["57a195b110e42fc9","4e8a3deb19536f31","d9ee0aa080c3f5a1","b71159cebfb83e6e","106c8de22ed8d1d4","5a883350d0ae01a3","8d0b1e22cc02c96a","fdd6b016045ea8bf","8570a80de81224f1","19154348693be6b6","ee248bd9c09cba0c","c2d21f63fc61294b","eb13c121a0995f2a","96cf8b51e360e98e","238450f5d97b2d2b"]
ids+=["0fe036c8ee34fb29","d2fd5a5b75deb8e6","0b03c518162a867e","11f411d10708dbb0","78b957aaaef79d41","0b050a6f79e6b255"]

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
