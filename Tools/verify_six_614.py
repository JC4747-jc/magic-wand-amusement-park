"""Standalone Python 3.10+ check of the local 614-image package. No extraction."""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import argparse,hashlib,json

def require(ok,context):
    if not ok:raise ValueError(context)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(entries,read,doc):
    expected={n+'/data.yaml' for n in doc['profiles']}
    for n,names in doc['profiles'].items():
        require(read(n+'/data.yaml').decode()==f'train: train/images\nval: valid/images\nnames: {json.dumps(names)}\n',n)
    counts=Counter()
    for key,r in doc['images'].items():
        n,s,kind,filename=key.split('/')
        require(n in doc['profiles'] and s in ('train','valid') and kind=='images',key)
        require(r['label']==n+'/'+s+'/labels/'+Path(filename).stem+'.txt',key)
        expected.update((key,r['label']))
        require(digest(read(key))==r['sha256'],key)
        label=read(r['label'])
        require(digest(label)==r['label_sha256'],r['label'])
        counts[s]+=1
        counts['boxes']+=len(label.splitlines())
        counts['background']+=int(not label.splitlines())
    require(sorted(entries)==sorted(expected),'missing, duplicate or unexpected files')
    require(counts==dict(train=518,valid=96,boxes=730,background=100),'wrong totals')
    return counts

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('archive',nargs='?',type=Path,default=Path('.codex-tmp/yolo-training/six-dev-614-20261218.zip'))
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    raw=(Path(__file__).resolve().parents[1]/'Reports/six-614-20261218/catalog.json').read_bytes()
    require(digest(raw)=='6c00ed75c52c0383e151785bc120629db23836e2a64f5a0108863391175256a0','catalog')
    doc=json.loads(raw)
    h=hashlib.sha256()
    with args.archive.open('rb') as f:
        for block in iter(lambda:f.read(1024**2),b''):h.update(block)
    require(h.hexdigest()==doc['archive'],'archive')
    with ZipFile(args.archive) as z:
        entries=z.namelist()
        print(dict(verify(entries,z.read,doc)))
        if not args.self_test:return
        first=next(iter(doc['images']))
        label=doc['images'][first]['label']
        for files,bad in [(entries+['pet/test/images/leak.jpg'],None),(entries[1:],None),
                          (entries+[first],None),(entries,first),(entries,label),(entries,'room/data.yaml')]:
            try:verify(files,lambda k:z.read(k)+(b'!' if k==bad else b''),doc)
            except ValueError:continue
            raise RuntimeError('unexpected acceptance')
        print('PASS: six in-memory corruption checks')
if __name__=='__main__':main()
