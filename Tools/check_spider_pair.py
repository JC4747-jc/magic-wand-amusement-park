"""Check a held spider pair against locked inputs without running inference."""
from lock_six_test_20261218 import BASE,PIN,LOCK,perceptual,sha,check,Image,ImageOps,Path,ZipFile,io,json,hashlib

ROOT=BASE.parent
REPORT=Path('Reports/bugs-pair-20261218')
KEY='inat-photo-747009561'
LABEL=Path('Reports/bugs-scope-20261218')/(KEY+'.proposed.txt')
DEVPIN='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
def pinned(p,h):
    b=p.read_bytes()
    check(sha(b)==h,p)
    return b

def signature(raw):
    with Image.open(io.BytesIO(raw)) as img:
        rgb=img.convert('RGB')
    return {perceptual(rgb),perceptual(ImageOps.mirror(rgb))}

def run():
    manifests={
        'TrainingData/bugs-inat-field-context-20261123-v2.json':'47e2c63c98c3d3383d6cc3700ebc95ece55d9f9f34f0c0f5d879f97a5f93d858',
        'Reports/public-bugs-field-finetune-picf-20261123/independent-input.json':'9ed994c780399b54bea4dae369b15e6ac2d436b03f63fb1ba11c1b7dedbd2253',
        'Reports/public-bugs-specialist-holdout-20261123-v2/frozen-input.json':'ef288910d3107cc6082284b468f505241fa229b36ef6c081a9a521322039a913',
        LOCK.as_posix():'69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a'}
    def read_manifest(k,h):
        path=Path(k)
        if not path.exists() and k.endswith('/independent-input.json'):
            path=Path('Reports/bugs-win-field-finetune-20261123/picf-independent-input.json')
        return json.loads(pinned(path,h))
    src,a,b,locked=[read_manifest(k,h) for k,h in manifests.items()]
    row,=[r for r in src['rows'] if r['key']==KEY]
    check(row['decision']=='hold' and row['license_code']=='cc0','source')
    raw=pinned(Path(row['source_path']),row['sha256'])
    frame=pinned(Path(row['camera_path']),row['camera_sha256'])
    lab=pinned(LABEL,'e07196c6197fc0ed7b88b38fa3e744da19d2df0af352d12395fc92fb8c9071ac')
    tokens=[str(row[k]).lower().encode() for k in ('author','source_group','photo','observation','sha256','camera_sha256','pixel_sha256')]
    def clean(blob,where):
        data=blob.lower()
        check(not any(t in data for t in tokens),where)
    registry={}
    for path in sorted(Path('TrainingData').rglob('*.json')):
        content=path.read_bytes()
        if path.as_posix()==next(iter(manifests)):
            content=json.dumps([r for r in src['rows'] if r!=row]).encode()
        clean(content,path)
        registry[path.as_posix()]=sha(content)
    clean(json.dumps([d['records'] for d in (a,b,locked)]).encode(),'evaluation')
    seen=a['checked_previous_images'].copy()
    check(seen.pop(row['source_path'])==row['sha256'],'candidate history')
    for k,v in b['checked_previous_images'].items():
        check(seen.setdefault(k,v)==v,k)
    for d in (a,b):
        for r in d['records']:
            check(seen.setdefault(r['source_path'],r['sha256'])==r['sha256'],r['key'])
    sig=signature(raw)|signature(frame)
    stats={}
    def compare(group,blob):
        check(sha(blob) not in (row['sha256'],row['camera_sha256']),group)
        vals=signature(blob)
        dist=min((x^y).bit_count() for x in sig for y in vals)
        stat=stats.setdefault(group,dict(count=0,minimum=64))
        stat['count']+=1
        stat['minimum']=min(stat['minimum'],dist)
        check(dist>7,(group,dist))
    for k,v in seen.items():
        compare('historical',pinned(Path(k),v))
    for path,h in [(ROOT/'six-dev-652-20261218.zip',DEVPIN),(BASE,PIN)]:
        with path.open('rb') as f:
            check(hashlib.file_digest(f,'sha256').hexdigest()==h,path)
        with ZipFile(path) as z:
            if path==BASE:
                clean(z.read('index.json'),'active index')
                for r in locked['records']:
                    blob=z.read(r['image'])
                    check(sha(blob)==r['image_sha256'],r['id'])
                    compare('locked',blob)
            else:
                for key in z.namelist():
                    if '/images/' in key:
                        compare(key.split('/')[1],z.read(key))
    check([stats[g]['count'] for g in ('train','valid','locked')]==[556,96,90],'counts')
    return dict(manifests=manifests,registry_count=len(registry),registry_digest=sha(json.dumps(registry).encode()),
                stats=stats,dev=DEVPIN,active=PIN,proposal=KEY,label=sha(lab),frame=row['camera_sha256'],
                status='REVIEW_ONLY_UNASSIGNED',training_approved=False)

if __name__=='__main__':
    result=run()
    print(result['stats'],result['registry_count'])
    REPORT.mkdir(exist_ok=True)
    path=REPORT/'comparison.json'
    blob=json.dumps(result,indent=2).encode()+b'\n'
    if not path.exists():
        with path.open('xb') as f:f.write(blob)
    pinned(path,sha(blob))

