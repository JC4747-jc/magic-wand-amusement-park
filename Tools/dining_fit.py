"""Four new development photos. Reuse base and indoor trees without copying."""
from indoor_dataset import (prepare_indoor,root,target,verify,reserve,dest as indoor,
    Path,pinned,require,save,sha,canonical,json,digest,Image,BytesIO)
from collections import Counter
from windows_statue_training_policy import ROOT

batch='dining-perspective-20261219'
pin='3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9'
out=ROOT/'Reports/dining-fit-20261219'
dest=target.parent/('dining-'+pin[:12])

def prepare_dining(profile,create=False):
    require(profile=='room','only room')
    base,names,data=prepare_indoor(profile)
    stats=data['profiles'][profile]
    doc=json.loads(pinned(ROOT/'Reports'/batch/'binding.json',pin))
    require(doc['classes'][profile]==names and not doc['training_approved'] and doc['split'] is None,'candidate')
    require(dest.resolve()==dest,'unexpected destination')
    files={}
    additions=Counter()
    for row in doc['records']:
        if 'hold' in row:continue
        i=str(row['source']['id'])
        key='commons-'+i
        raw=pinned(root/batch/(i+'.jpg'),row['sha256'])
        with Image.open(BytesIO(raw)) as im:
            require(list(im.size)==row['size'] and im.format=='JPEG' and im.getexif().get(274,1)==1,key)
            im.load()
        label=pinned(ROOT/'Reports'/batch/'labels/room'/(key+'.txt'),row['label'])
        verify(label,dict(profile=profile,gt=row['gt'],size=row['size']))
        additions.update(c for c,_ in row['gt'])
        files['images/'+key+'.jpg']=raw
        files['labels/'+key+'.txt']=label
    require(len(files)==8 and additions=={'chair':18,'dining table':4},'additions')
    stats['train']['images']+=4
    stats['train']['classes']=dict(Counter(stats['train']['classes'])+additions)
    files['data.yaml']=canonical(dict(train=['../'+target.name+'/room/train/images',
        '../'+indoor.name+'/room/images','images'],val='../'+target.name+'/room/valid/images',names=names))
    expected={k:sha(v) for k,v in files.items()}
    manifest=canonical(dict(source=pin,base=data['dev_sha256'],files=expected,
                            profiles={profile:stats},approved=False))
    if create:
        reserve()
        for k,v in files.items():
            require((dest/k).resolve()==dest/k,k)
            save(dest/k,v)
        save(out/'manifest.json',manifest)
    require({p.relative_to(dest).as_posix():digest(p) for p in dest.rglob('*') if p.is_file()}==expected,'tree')
    pinned(out/'manifest.json',sha(manifest))
    return dest/'data.yaml',names,dict(dev_sha256=sha(manifest),profiles={profile:stats})

if __name__=='__main__':print(prepare_dining('room',True)[2])
