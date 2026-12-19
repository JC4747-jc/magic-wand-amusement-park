"""Index existing approved-for-readback paths. Never grant training or evaluation approval."""
import json
from collections import Counter,defaultdict
from pathlib import Path
from bugs261_candidate import write
from garden_candidate import check_groups,base_pin
from field_coverage import decode
from source_boundary794 import (development,inventory,identities,fingerprints,matches,
    pinned,require,canonical,sha,reports)
from label_tree_detail import tags
from bug_review import tags as bugtags
from materialize_six_candidates import target,CLASSES,save

out=reports/'six786-20261219'
pins={
 'six-ready-20261219/manifest.json':base_pin,
 'indoor-fit-20261219/manifest.json':'b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab',
 'dining-fit-20261219/manifest.json':'ea75e3b3970cf4354389db50e98a49d9e3795949a5fd33d11e4d876158f931b6',
 'chair-review-20261219/manifest.json':'b1ead4999fb4a842bf801a31f3f8f2b1d9e2b3810441268d9a0f4d2538404673',
 'bugs261-20261219/candidate.json':'43b3a5cc85506949e3e6217f1ff3c1f3725f7c1a809e5286e30ca1bda96e9367',
 'garden207-20261219/candidate.json':'8b45735230b937b7eb23754cda6990c5947f66e7f6369e792b3be9dbc3f19ef8',
 'bugs-review-20261219/queue.json':'bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802'}
excluded='bugs/oi-41eec28d727a251d'

def guard(rows,source,blind):
    keys=set()
    groups={}
    side={'train':{},'valid':{}}
    for r in rows:
        k,s=r['key'],r['side']
        require(k!=excluded and k not in keys,k)
        keys.add(k)
        for token in ['group:'+r['group'],'image:'+r['image']]:
            require(groups.setdefault(token,s)==s,'split collision '+k)
        side[s][k]=source[k]
    require(not matches(side['train'],side['valid']),'source collision')
    require(not matches({k:source[k] for k in keys},blind),'blind collision')
    return {s:len(v) for s,v in side.items()}

def build(root):
    root=root.resolve(strict=True)
    base,indoor,dining,chair,bugs,garden,queue=[json.loads(pinned(reports/k,h)) for k,h in pins.items()]
    require(base['classes']==CLASSES,'class order')
    dev,_=development()
    _,_,bt,_=inventory()
    blind={k:fingerprints(identities(v)) for k,v in bt.items()}
    require(len(bt)==110 and len(dev)==794,'historical membership')
    source={k:v[2] for k,v in dev.items()}
    extra_pins={}
    for batch,pin in garden['sources'].values():
        path=batch+'/binding.json'
        extra_pins[path]=pin
        for r in json.loads(pinned(reports/path,pin))['records']:
            if r['status']=='hold':continue
            k=r['source']['profile'] if 'profile' in r['source'] else 'statue'
            key=k+'/commons-'+str(r['source']['id'])
            require(key not in source,key)
            source[key]=fingerprints(identities(tags(r['source'])))
    for r in queue['records']:
        key='bugs/'+r['key']
        require(key not in source,key)
        source[key]=bugtags(r)
    items={}
    def put(k,s,g,path,h,label):
        require(k not in items and k.split('/')[1]==path.stem,k)
        items[k]=dict(key=k,side=s,group=g,path=path.as_posix(),image=h,label=label)
    def old(doc,folder,k,s,g,rel):
        lab=Path(rel).parent.parent/'labels'/(Path(rel).stem+'.txt')
        put(k,s,g,Path(folder)/rel,doc['files'][rel],doc['files'][lab.as_posix()])
    for r in base['records']:
        old(base,target.name,r['key'],r['side'],r['group'],r['path'])
    for t in indoor['groups']:
        g=t['group']
        for p in t['profiles']:
            old(indoor,'indoor-extra-61b8e9fa31b6',p+'/'+g,'train',g,p+'/images/'+g+'.jpg')
    for doc,folder in [(dining,'dining-3520883efcf4'),(chair,'chair-extra-r1')]:
        for rel in doc['files']:
            if rel.startswith('images/'):
                g=Path(rel).stem
                old(doc,folder,'room/'+g,'train',g,rel)
    require(set(items)=={k for k,v in dev.items() if v[0]!='supplement'},'base keys')
    for k,r in items.items():
        require((r['side'],r['image'])==dev[k][:2],k)
    removed=items.pop(excluded)
    check_groups(garden['records'])
    observers={k:g for g,keys in bugs['groups'].items() for k in keys}
    for doc,profiles in [(garden,{'statue','tree'}),(bugs,{'bugs'})]:
        require(not doc['training_approved'] and not doc['independent_review_verified'],'scope')
        for key,s,h,l,*group in doc['records']:
            p,n=key.split('/')
            if key in items:
                t=items[key]
                require([s,h,l]==[t['side'],t['image'],t['label']] and (not group or group==[t['group']]),key)
            else:
                require(s=='train' and key not in dev,key)
                g=group[0] if group else observers[n]
                folder=Path(doc['folder'])/(p if group else '')
                put(key,s,g,folder/s/'images'/(n+'.jpg'),h,l)
        require({r[0] for r in doc['records']}=={k for k in items if k.split('/')[0] in profiles},'profile membership')
    rows=[items[k] for k in sorted(items)]
    sizes=guard(rows,source,blind)
    require(sizes==dict(train=690,valid=96) and len({r['image'] for r in rows})==782,'coverage')
    require(not any(r['image']==removed['image'] for r in rows),'excluded photo')
    totals={p:{} for p in CLASSES}
    lists=defaultdict(list)
    for r in rows:
        k,s=r['key'],r['side']
        p=k.split('/')[0]
        im=root/r['path']
        txt=im.parent.parent/'labels'/(im.stem+'.txt')
        require(im.resolve()==im and txt.resolve()==txt and im.is_relative_to(root),k)
        pinned(im,r['image'])
        labels=decode(pinned(txt,r['label']),p,(1,1))
        t=totals[p].setdefault(s,dict(images=0,empty=0,classes=Counter()))
        t['images']+=1
        t['empty']+=int(not labels)
        t['classes'].update(c for c,*_ in labels)
        lists[p+'/'+s+'.txt'].append(str(im))
    require(all(set(t['classes'])==set(CLASSES[p]) for p in totals for t in totals[p].values()),'class coverage')
    return dict(records=rows,excluded=removed,profiles=totals,classes=CLASSES,inputs={**pins,**extra_pins},
                sizes=sizes,unique_images=782,blind_metadata=len(blind),training_approved=False,
                independent_review_verified=False,accepted_for_deployment=False),lists

def materialize():
    doc,lists=build(target.parent)
    folder=target.parent/('six786-'+sha(canonical(doc))[:12])
    files={n:('\n'.join(v)+'\n').encode() for n,v in lists.items()}
    for p,names in CLASSES.items():
        files[p+'/data.yaml']=canonical(dict(path=(folder/p).as_posix(),names=names,train='train.txt',val='valid.txt'))
    for n,b in files.items():
        write(folder/n,b)
    doc.update(folder=folder.name,hashes={n:sha(b) for n,b in files.items()})
    out.mkdir(exist_ok=True)
    save(out/'manifest.json',canonical(doc))
    print(sha(canonical(doc)),folder,doc['sizes'])

def screen(root,inputs,links,frames,fingerprint):
    from picf_inventory import cache
    from zipfile import ZipFile
    from io import BytesIO
    doc,_=build(root)
    inputs.update(doc['inputs'])
    inputs['active_records']=sha(canonical(doc['records']))
    groups={}
    active=set()
    def append(path,digest,key,group,side):
        require(path.resolve()==path,key)
        frames.append(fingerprint(pinned(path,digest),key,group,side))
        if group in groups:
            links[key]=groups[group]
        else:
            groups[group]=key
    root=root.resolve(strict=True)
    for r in doc['records']:
        active.add(r['key'])
        append(root/r['path'],r['image'],r['key'],r['group'],r['side'])
    r=doc['excluded']
    append(root/r['path'],r['image'],r['key'],r['group'],'excluded')
    archive='edge-chair-20261219/supplement63.zip'
    inputs[archive]='f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152'
    with ZipFile(BytesIO(pinned(reports/archive,inputs[archive]))) as z:
        for r in json.loads(z.read('index.json'))['records']:
            key=r['profile']+'/'+r['key']
            append(cache/r['local'],r['image'],key,r['key'],'supplement')
    for name,pin in inputs.items():
        if name.endswith('/binding.json'):
            for r in json.loads(pinned(reports/name,pin))['records']:
                if r['status']=='hold':
                    i=str(r['source']['id'])
                    key='held/commons-'+i
                    append(cache/Path(name).parent/(i+'.jpg'),r['sha256'],key,key,'held')
    queue='bugs-review-20261219/queue.json'
    for r in json.loads(pinned(reports/queue,inputs[queue]))['records']:
        key='bugs/'+r['key']
        if key not in active:
            require(r['kind']=='hold',key)
            append(cache/r['batch']/'frames'/(r['key']+'.jpg'),r['frame'],key,r['group'],'held')
    counts=Counter(f['split'] for f in frames)
    require(counts==dict(train=690,valid=96,held=20,supplement=63,excluded=1),'capture scope')
    require(len({f['key'] for f in frames})==870,'duplicate key')
    return dict(profiles=doc['profiles'],active=doc['sizes'],active_unique=doc['unique_images'],
                screened=counts,blind_hashes=doc['blind_metadata'])

if __name__=='__main__':materialize()
