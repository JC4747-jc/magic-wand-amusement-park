"""Index reviewed development probes without copying images or changing the YOLO splits."""
from label_tree_detail import quarantine,tags,verify,CLASSES,Image,BytesIO,root,Path,json,pinned,save,canonical,sha,require,Counter
from zipfile import ZipFile,ZipInfo
from math import isfinite
from wood_collect import identities
report=Path('Reports/table-pair-20261219')
batches={
 'tree':('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'),
 'statue':('bronze-detail-20261219','8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a'),
 'room':('sofa-detail-20261219','0111c87817cae4ae165dd39e9ada6adaf22e64eb018888ada57dccf402d0fb5f')}
extra={
 'pair':('table-pair-20261219','24146f981f0b4242215d313c0bed04ae2ab7437e470f73322b4c404d880d88bc'),
 'office':('office-20261219','21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945'),
 'lounge':('lounge-20261219','a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1'),
 'wood':('wood-20261219','fe409106ee1ec7656bcbed97d3a0f0ba46b6950cbe5cdf2e3fecf229638561eb')}
def build(extra=extra,output=report/'supplement52.zip',expected=(52,41,49,23)):
    seen,blind=quarantine()
    existing=json.loads(pinned(Path('Reports/chair-review-20261219/loader.json'),'c92213903fd2247511ccb5e85608d9a3b0f75b6e471ae826dc51e5c453a2e7ab'))
    images=set()
    entries=[]
    holds=[]
    labels={}
    counts=Counter()
    require(len(blind)==110,'blind')
    for group,(batch,pin) in (batches|extra).items():
        p='room' if group in extra else group
        folder=Path('Reports')/batch
        doc=json.loads(pinned(folder/'binding.json',pin))
        require(doc['classes']=={p:CLASSES[p]} and doc['split'] is None and not doc['training_approved'],p)
        require(set(CLASSES[p])==set(existing['profiles'][p]['train']['classes']),p)
        for row in doc['records']:
            s=row['source']
            oi='account' in s
            key=('oi-' if oi else 'commons-')+str(s['id'])
            keys=identities(s) if oi else tags(s)
            require(not keys&seen and row['sha256'] not in blind|images,key)
            images.add(row['sha256'])
            seen.update(keys)
            lab=folder/'labels'/p/(key+'.txt')
            if 'hold' in row:
                require(not lab.exists() and 'gt' not in row,key)
                holds.append(key)
                continue
            rel=batch.split('/')[0]+'/'+str(s['id'])+'.jpg'
            raw=pinned(root/rel,row['sha256'])
            with Image.open(BytesIO(raw)) as im:
                im.load()
                require(list(im.size)==row['size'] and im.getexif().get(274,1)==1 and im.format=='JPEG',key)
                w,h=im.size
            label=pinned(lab,row['label'])
            verify(label,dict(profile=p,gt=row['gt'],size=row['size']))
            for line,(name,b) in zip(label.splitlines(),row['gt'],strict=True):
                c,x,y,u,v=map(float,line.split())
                require(c==CLASSES[p].index(name) and u>0 and v>0,key)
                actual=[(x-u/2)*w,(y-v/2)*h,(x+u/2)*w,(y+v/2)*h]
                require(all(isfinite(a) and abs(a-z)<1e-6 for a,z in zip(actual,b,strict=True)),key)
                counts[name]+=1
            member=p+'/labels/'+key+'.txt'
            labels[member]=label
            entries.append(dict(key=key,profile=p,local=rel,image=row['sha256'],member=member,
                                label=row['label'],gt=row['gt'],size=row['size'],page=s['page'],author=s['author'],license=s['license']))
    total,held,chairs,couches=expected
    require(len(entries)==len(labels)==total and len(holds)==held and counts=={'chair':chairs,'couch':couches,'dining table':2,'bed':3,'Tree':7,'BronzeBeast':4},counts)
    require(sorted(r['key'] for r in entries if not r['gt'])==['oi-238450f5d97b2d2b','oi-96cf8b51e360e98e','oi-d7d3cd41bacca7b5'],'control')
    info=dict(use='supplemental-development-only',training_approved=False,independent_test=False,
              inputs=batches|extra,classes={p:CLASSES[p] for p in batches},records=entries,held=holds,counts=counts)
    labels['index.json']=canonical(info)
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for k,v in sorted(labels.items()):z.writestr(ZipInfo(k),v)
    with ZipFile(BytesIO(buf.getvalue())) as z:
        require(z.testzip() is None and {k:z.read(k) for k in z.namelist()}==labels,'archive')
    save(output,buf.getvalue())
    print(counts,len(entries),len(holds),sha(buf.getvalue()),sha(labels['index.json']))
if __name__=='__main__':build()




