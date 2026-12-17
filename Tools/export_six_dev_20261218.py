"""Local-only development input. Keep source and licence manifests with the parent archive."""
from lock_six_test_20261218 import BASE, LOCK, PIN, ZipFile, check, sha, json, hashlib
from zipfile import ZipInfo
from collections import Counter

OUT=BASE.with_name('six-dev-20261218.zip')

def entries(z):
    idx=json.loads(z.read('index.json'))
    locked=json.loads(LOCK.read_bytes())
    reserved={v for r in locked['records'] for v in (r['id'],r['image_sha256'])}
    for profile,names in sorted(locked['names'].items()):
        yield profile+'/data.yaml',('train: train/images\nval: valid/images\nnames: '+json.dumps(names)+'\n').encode()
    for r in idx['records']:
        if r['split']=='test':
            continue
        check(r['split'] in ('train','valid') and r['id'] not in reserved and r['image_sha256'] not in reserved,r['id'])
        for field in ('image','label'):
            p=r[field]
            check(p.startswith(f"{r['profile']}/{r['split']}/{field}s/") and '..' not in p,p)
            data=z.read(p)
            check(sha(data)==r[field+'_sha256'],p)
            yield p,data

if __name__=='__main__':
    with BASE.open('rb') as f:
        check(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'baseline')
    check(sha(LOCK.read_bytes())=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','lock')
    with ZipFile(BASE) as src:
        if not OUT.exists():
            with ZipFile(OUT,'x') as dest:
                for k,v in entries(src):
                    dest.writestr(ZipInfo(k),v)
        with ZipFile(OUT) as dest:
            check(len(dest.namelist())==len(set(dest.namelist()))==1158 and not dest.testzip(),'entries')
            check(not any('/test/' in p for p in dest.namelist()),'test path')
            found=set()
            for k,v in entries(src):
                check(dest.read(k)==v,k)
                found.add(k)
            check(found==set(dest.namelist()),'unexpected entry')
            print(Counter(k.split('/')[1] for k in found if '/images/' in k))
    with OUT.open('rb') as f:
        print(OUT.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest())

