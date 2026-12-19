"""Development loader input. Leave original training and validation trees read-only."""
from io import BytesIO
from zipfile import ZipFile
import json
from bugs_source_candidate import build as baseline, target, canonical, sha, require, pinned, reports
from picf_bug_candidates import collect, out, root, save

old='98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c'
extra='80dbfba2a8aff08f436662a6a29385e6d810ff9bd88ac62d7a5b03a5ae1a7eee'
dest=reports/'bugs261-20261219'

def write(path,data):
    require(path.resolve()==path,path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    require(path.read_bytes()==data,path)

def build():
    base=baseline()
    require(sha(canonical(base))==old,'old split')
    manifest,blob=collect()
    require(pinned(out/'bugs34.zip',extra)==blob,'extra')
    folder=target.parent/('bugs261-'+sha((old+extra).encode())[:12])
    lists={s:(target.parent/base['folder']/(s+'.txt')).read_text(encoding='utf8').splitlines()
           for s in ('train','valid')}
    records=list(base['records'])
    boxes={s:c.copy() for s,c in base['boxes'].items()}
    with ZipFile(BytesIO(blob)) as archive:
        for row in manifest['records']:
            k=row['key']
            im=pinned(root/row['batch']/'frames'/(k+'.jpg'),row['frame'])
            label=archive.read(row['member'])
            require(sha(label)==row['label'],k)
            image=folder/'train/images'/(k+'.jpg')
            write(image,im)
            write(folder/'train/labels'/(k+'.txt'),label)
            lists['train'].append(str(image))
            records.append(['bugs/'+k,'train',row['frame'],row['label']])
            boxes['train'].update(row['classes'])
    require(len({r[0] for r in records})==len({r[2] for r in records})==len(records)==261,'overlap')
    require(len(lists['train'])==245 and len(lists['valid'])==16,'sizes')
    config=dict(names=manifest['names'],path=folder.as_posix(),train='train.txt',val='valid.txt')
    files={s+'.txt':('\n'.join(v)+'\n').encode() for s,v in lists.items()}
    files['bugs.yaml']=canonical(config)
    require(sha(files['valid.txt'])==base['hashes']['valid.txt'],'validation changed')
    for name,data in files.items():
        write(folder/name,data)
    return dict(folder=folder.name,records=records,boxes=boxes,count={s:len(v) for s,v in lists.items()},
                hashes={k:sha(v) for k,v in files.items()},base=old,extra=extra,groups=manifest['groups'],
                training_approved=False,independent_review_verified=False,accepted_for_deployment=False)

if __name__=='__main__':
    candidate=build()
    dest.mkdir(exist_ok=True)
    save(dest/'candidate.json',canonical(candidate))
    print(sha(canonical(candidate)),candidate['boxes'],candidate['folder'])
