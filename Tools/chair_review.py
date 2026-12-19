"""Development overlay only. Keep the old labels and all original splits intact."""
from dining_fit import (prepare_dining, root, target, verify, reserve, dest as dining,
                        indoor, pinned, require, save, sha, canonical, json, Image,
                        BytesIO, ROOT, Counter)
from indoor_dataset import prepare_716, prepare_indoor
from bronze_field import guard, download
from PIL import ImageDraw
import time, sys

batch='chair-back-20261219'
pin='bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669'
report=ROOT/'Reports/chair-review-20261219'
base=target.parent
extra=base/'chair-extra-r1'
photos={
 102126742:'f472ba08e19001bf8eee24d3b9f510a3fe935d9e395375c3065202a0af7bc688',
 113884609:'369a6e54f18be4ee460323309a207adb566379a6b1ac28a42ad5f0d20d0f62c6'}
# Verified on 1280-wide copies. Output coordinates refer to original training thumbnails.
revision=[[16,98,445,419],[102,220,325,419],[201,101,246,134],[236,52,307,113],
          [328,94,389,112],[424,118,457,186],[378,159,463,419]]

def overlay(names,fetch):
    src=ROOT/'Reports'/batch
    doc=json.loads(pinned(src/'binding.json',pin))
    require(names==doc['classes']['room'] and doc['blindHashes']==110,'class order')
    files={}
    evidence=[]
    sheet=Image.new('RGB',(1000,506),'#242424')
    for row in doc['records']:
        if 'hold' in row:continue
        s=row['source']
        i=s['id']
        key=f'commons-{i}'
        path=root/batch/f'large-{i}.jpg'
        url=s['url'].replace('/500px-','/1280px-')
        if fetch and not path.exists():
            guard()
            time.sleep(3)
            data=download(url,1200000)
            require(sha(data)==photos[i],i)
            save(path,data)
        with Image.open(BytesIO(pinned(path,photos[i]))) as large:
            require(large.width==1280 and abs(large.height*500/1280-row['size'][1])<1,i)
            large.load()
        raw=pinned(root/batch/f'{i}.jpg',row['sha256'])
        old=pinned(src/'labels/room'/f'{key}.txt',row['label'])
        verify(old,dict(profile='room',gt=row['gt'],size=row['size']))
        im=Image.open(BytesIO(raw)).convert('RGB')
        w,h=im.size
        draw=ImageDraw.Draw(im)
        gt=row['gt'] if i==102126742 else [[n,b] for (n,_),b in zip(row['gt'],revision,strict=True)]
        lines=[]
        for j,(n,b) in enumerate(gt):
            x,y,X,Y=b
            require(0<=x<X<=w and 0<=y<Y<=h,i)
            lines.append(str(names.index(n))+' '+' '.join(format(q,'.17g') for q in
                       ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            draw.rectangle((x,y,X-1,Y-1),outline=['magenta','cyan','yellow','lime','blue','orange','violet'][j],width=2)
        label=('\n'.join(lines)+'\n').encode()
        verify(label,dict(profile='room',gt=gt,size=[w,h]))
        require((old==label)==(i==102126742),i)
        sheet.paste(im,(500*len(evidence),0))
        evidence.append(dict(key=key,detail=url,detailHash=photos[i],original=row['label'],gt=gt))
        files[f'images/{key}.jpg']=raw
        files[f'labels/{key}.txt']=label
    require(len(evidence)==2,'two photos')
    buf=BytesIO()
    sheet.save(buf,format='PNG')
    save(root/batch/'revised.png',buf.getvalue())
    return files,evidence,sha(buf.getvalue())

def build(fetch=False):
    reserve()
    require(extra.resolve()==extra,'redirected path')
    stats={}
    manifests={}
    configs={}
    for p in ['room','plant','statue','tree','bugs','pet']:
        prepare={'room':prepare_dining,'plant':prepare_indoor}.get(p,prepare_716)
        _,names,meta=prepare(p)
        manifests[p]=meta['dev_sha256']
        stats[p]=meta['profiles'][p]
        train=[target/p/'train/images']
        if p in ('room','plant'):train.append(indoor/p/'images')
        if p=='room':
            files,records,review=overlay(names,fetch)
            for k,v in files.items():
                require((extra/k).resolve()==extra/k,k)
                save(extra/k,v)
                if k.startswith('labels/'):save(report/k,v)
            require({f.relative_to(extra).as_posix():sha(f.read_bytes()) for f in extra.rglob('*') if f.is_file()}
                    =={k:sha(v) for k,v in files.items()},'changed overlay')
            train.extend([dining/'images',extra/'images'])
            stats[p]['train']['images']+=2
            stats[p]['train']['classes']['chair']+=9
            stats[p]['train']['classes']['dining table']+=2
        relative=lambda d:'../'+d.relative_to(base).as_posix()
        configs[p]=canonical(dict(train=list(map(relative,train)),val=relative(target/p/'valid/images'),names=names))
    require(sum(s[k]['images'] for s in stats.values() for k in ('train','valid'))==731,'count')
    for p,v in configs.items():save(report/'portable-731'/f'{p}.yaml',v)
    result=dict(base=manifests,source=pin,records=records,review=review,profiles=stats,
                files={k:sha(v) for k,v in files.items()},configs={p:sha(v) for p,v in configs.items()},
                approved=False,independent_review_verified=False)
    save(report/'manifest.json',canonical(result))
    print(sha(canonical(result)),review,stats['room'])
if __name__=='__main__':build(sys.argv[1:]==['--fetch'])
