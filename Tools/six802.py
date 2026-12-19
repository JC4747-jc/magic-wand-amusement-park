"""Extend only training candidates. Preserve all six validation lists byte for byte."""
import json
from io import BytesIO
from zipfile import ZipFile
from collections import Counter
from six786 import (build as baseline,development,inventory,identities,fingerprints,matches,
    pinned,require,canonical,sha,reports,tags,bugtags,write,decode,target,CLASSES,save)
from legacy45 import read,root as cache
from wood_collect import identities as oi_tags

out=reports/'six802-20261219'
prior='six786-20261219/manifest.json'
pin='916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946'
batches={
 'statue':('bronze-animals-20261219','80c445a5fb9071b0f0d8bcf71696e7477c8ec7029011c9699cc1fcef65a7501e'),
 'room':('indoor-mix-20261219','fa3142235798b74e06c034bc0774fa865af550a1c7fcdd45729354d3ce5d1703')}

def tokens(r):
    s=r['source']
    return fingerprints(identities(oi_tags(s) if 'account' in s else tags(s)))

def history(doc):
    old={k:v[2] for k,v in development()[0].items()}
    for k,r in read({}).items():
        old['legacy/'+k]=tokens(r)
    for path,h in doc['inputs'].items():
        if path.endswith('/binding.json'):
            for r in json.loads(pinned(reports/path,h))['records']:
                old[path+'/'+str(r['source']['id'])]=tokens(r)
        if path.endswith('/queue.json'):
            for r in json.loads(pinned(reports/path,h))['records']:
                old['bugs/'+r['key']]=bugtags(r)
    blind={k:fingerprints(identities(v)) for k,v in inventory()[2].items()}
    require(len(old)==915 and len(blind)==110,'history counts')
    return old,blind

def build(root,create=False):
    doc,lists=baseline(root)
    original=json.loads(pinned(reports/prior,pin))
    require(all(original[k]==v for k,v in doc.items()),'baseline mismatch')
    old,blind=history(doc)
    doc['inputs'][prior]=pin
    new={}
    images={r['image'] for r in doc['records']}|{doc['excluded']['image']}
    held=[]
    files={}
    for p,(batch,h) in batches.items():
        path=batch+'/binding.json'
        doc['inputs'][path]=h
        data=json.loads(pinned(reports/path,h))
        require(data['classes']==CLASSES[p] and data['split'] is None and not data['training_approved'],p)
        with ZipFile(BytesIO(pinned(reports/batch/'labels.zip',data['labels']))) as z:
            require(len(z.namelist())==8 and z.testzip() is None,p)
            for r in data['records']:
                i=str(r['source']['id'])
                stem='commons-'+i
                k=p+'/'+stem
                require(k==r['key']==r['group'] and k not in new and k not in old and r['split'] is None,k)
                new[k]=tokens(r)
                raw=pinned(cache/batch/(i+'.jpg'),r['sha256'])
                require(r['sha256'] not in images,k)
                images.add(r['sha256'])
                if r['status']=='hold':
                    require('member' not in r,k)
                    held.append(k)
                    continue
                require(r['status']=='pending-review' and r['member']==p+'/labels/'+stem+'.txt',k)
                label=z.read(r['member'])
                require(sha(label)==r['label'],k)
                boxes=decode(label,p,r['size'])
                for (cls,*xy),(name,rect) in zip(boxes,r['gt'],strict=True):
                    require(cls==name and max(abs(a-b) for a,b in zip(xy,rect,strict=True))<1e-5,k)
                prefix='added-'+h[:12]+'/'+p+'/train/'
                image=prefix+'images/'+stem+'.jpg'
                files[image]=raw
                files[prefix+'labels/'+stem+'.txt']=label
                lists[p+'/train.txt'].append(str(root/image))
                doc['records'].append(dict(key=k,group=k,image=r['sha256'],label=r['label'],path=image,side='train'))
                t=doc['profiles'][p]['train']
                t['images']+=1
                t['classes'].update(c for c,*_ in boxes)
    conflicts=matches(new,old)+matches(new,blind)+[x for x in matches(new,new) if x[0]<x[1]]
    require(not conflicts,conflicts)
    require(len(new)==24 and len(held)==8 and len(files)==32,'batch coverage')
    require(Counter(r['side'] for r in doc['records'])==dict(train=706,valid=96),'sizes')
    for name,b in files.items():
        if create:write(root/name,b)
        pinned(root/name,sha(b))
    for p in CLASSES:
        name=p+'/valid.txt'
        require(sha(('\n'.join(lists[name])+'\n').encode())==original['hashes'][name],name)
    doc.update(sizes=dict(train=706,valid=96),unique_images=len(images)-1-len(held),
               new_holds=held,source_checks=dict(previous=len(old),blind=len(blind),incoming=len(new),conflicts=conflicts))
    return doc,lists

def screen(root,inputs,links,frames,fingerprint):
    from six786 import screen as original_screen
    from legacy45 import extend
    original_screen(root,inputs,links,frames,fingerprint)
    extend(inputs,frames,fingerprint)
    doc,_=build(root.resolve(strict=True))
    inputs.update(doc['inputs'])
    inputs['active_records']=sha(canonical(doc['records']))
    for batch,h in batches.values():
        for r in json.loads(pinned(reports/batch/'binding.json',h))['records']:
            raw=pinned(cache/batch/(str(r['source']['id'])+'.jpg'),r['sha256'])
            side='held' if r['key'] in doc['new_holds'] else 'train'
            frames.append(fingerprint(raw,r['key'],r['group'],side))
    counts=Counter(t['split'] for t in frames)
    require(len({t['key'] for t in frames})==939 and counts==dict(train=706,valid=96,
        legacy=45,held=28,supplement=63,excluded=1),'screen coverage')
    return dict(profiles=doc['profiles'],active=doc['sizes'],active_unique=doc['unique_images'],
                screened=counts,blind_hashes=doc['blind_metadata'])

if __name__=='__main__':
    doc,lists=build(target.parent,True)
    folder=target.parent/('six802-'+sha(canonical(doc))[:12])
    files={n:('\n'.join(v)+'\n').encode() for n,v in lists.items()}
    for p,names in CLASSES.items():
        files[p+'/data.yaml']=canonical(dict(path=(folder/p).as_posix(),names=names,train='train.txt',val='valid.txt'))
    for n,b in files.items():write(folder/n,b)
    doc.update(folder=folder.name,hashes={n:sha(b) for n,b in files.items()})
    out.mkdir(exist_ok=True)
    save(out/'manifest.json',canonical(doc))
    print(sha(canonical(doc)),folder,doc['sizes'])
