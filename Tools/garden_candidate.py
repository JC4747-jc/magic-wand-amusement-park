"""Create development lists without changing any original image, label or split."""
import json
from collections import Counter
from io import BytesIO
from zipfile import ZipFile
from materialize_six_candidates import target, CLASSES, pinned, canonical, sha, save
from field_coverage import decode, root
from source_boundary794 import reports
from bugs261_candidate import write

base_pin='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
sources={
    'tree':('tree-meadow-20261219','971a11394c06df54c568432857ed93052e13fe1efefa7e0c098a1f7d1bc93200'),
    'statue':('statue-garden-20261219','d3f797adf281c39d26b474158452f764134860e5a70896ddb629ab90b0c01337')}
out=reports/'garden207-20261219'
bull='statue/geo-3084637'
second='statue/commons-35617038'

def check_groups(rows):
    groups={}
    images=set()
    members={}
    for k,side,h,label,g in rows:
        if k in members or h in images or groups.setdefault(g,side)!=side:
            raise ValueError('duplicate or split conflict '+k)
        members[k]=(g,side)
        images.add(h)
    if any(members.get(k)!=(bull,'train') for k in (bull,second)):
        raise ValueError('Hereford group must remain together in training')

def build():
    if not __debug__:raise ValueError('enable checks')
    base=json.loads(pinned(reports/'six-ready-20261219/manifest.json',base_pin))
    folder=target.parent/('garden207-'+sha(canonical([base_pin,sources]))[:12])
    rows=[]
    files={}
    profiles={}
    for p,(batch,pin) in sources.items():
        doc=json.loads(pinned(reports/batch/'binding.json',pin))
        assert doc['classes']==base['classes'][p]==CLASSES[p]
        assert doc['split'] is None and not doc['training_approved'] and not doc['independent_review_verified']
        names=doc['classes']
        paths={'train':[],'valid':[]}
        counts={s:Counter() for s in paths}
        empty=Counter()
        def append(key,side,im,h,label,group,n):
            decoded=decode(label,p,(1,1))
            assert len(decoded)==n and key==p+'/'+im.stem
            paths[side].append(str(im))
            counts[side].update(c for c,*_ in decoded)
            empty[side]+=int(not decoded)
            rows.append([key,side,h,sha(label),group])
        for r in base['records']:
            if not r['key'].startswith(p+'/'):continue
            im=target/r['path']
            h=base['files'][r['path']]
            assert im.resolve()==im and im.parent==target/p/r['side']/'images'
            pinned(im,h)
            rel=p+'/'+r['side']+'/labels/'+im.stem+'.txt'
            label=pinned(target/rel,base['files'][rel])
            append(r['key'],r['side'],im,h,label,r['group'],r['boxes'])
        old=len(rows)
        included=[]
        with ZipFile(BytesIO(pinned(reports/batch/'labels.zip',doc['labels']))) as z:
            for r in doc['records']:
                if r['status']=='hold':
                    assert 'label' not in r and 'gt' not in r
                    continue
                assert r['status']=='pending-review'
                i=str(r['source']['id'])
                k=p+'/commons-'+i
                assert r.get('key',k)==k
                if k==second:
                    assert r['allowed_sides']==['train'] and r['keep_with']==bull
                im=folder/p/'train/images'/('commons-'+i+'.jpg')
                raw=pinned(root/batch/(i+'.jpg'),r['sha256'])
                label=z.read(r['member'])
                assert sha(label)==r['label']
                included.append(r['member'])
                write(im,raw)
                write(folder/p/'train/labels'/(im.stem+'.txt'),label)
                append(k,'train',im,r['sha256'],label,r.get('group',k),len(r['gt']))
            assert sorted(included)==sorted(z.namelist())
        assert len(rows)-old=={'tree':9,'statue':13}[p]
        for s,items in paths.items():
            files[p+'/'+s+'.txt']=('\n'.join(items)+'\n').encode()
        files[p+'/data.yaml']=canonical(dict(path=(folder/p).as_posix(),names=names,train='train.txt',val='valid.txt'))
        profiles[p]={s:dict(images=len(paths[s]),classes=counts[s],empty=empty[s]) for s in paths}
    check_groups(rows)
    assert len(rows)==207
    for name,data in files.items():
        write(folder/name,data)
    return dict(folder=folder.name,profiles=profiles,records=rows,base=base_pin,sources=sources,
                hashes={k:sha(v) for k,v in files.items()},training_approved=False,
                independent_review_verified=False,accepted_for_deployment=False)

if __name__=='__main__':
    result=build()
    out.mkdir(exist_ok=True)
    save(out/'candidate.json',canonical(result))
    print(sha(canonical(result)),result['profiles'],result['folder'])
