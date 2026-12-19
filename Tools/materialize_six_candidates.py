"""Create a local, isolated YOLO candidate tree without altering the source images."""
from six_inventory import (CLASSES,guard,guard_split,Path,sha,require,pinned,save,canonical,
    PAGE,OUT,template,json,urlsplit,url2pathname,verify,ZipFile,BytesIO,Counter)
from six_history import conflicts
from windows_statue_training_policy import RUNS
import shutil,re

report=Path('Reports/six-ready-20261219')
target=RUNS.parent/'datasets'/'six-candidate-dc27bb2691f4'
pins={
 'credits':'dc27bb2691f4e226323cbd8065476dff737d608ea721a2efebbf57f3a8224a32',
 'checks':'877a09277fe4c072b302108a8f22503b79d07b1993dc530fa7ac1644d79c44ee',
 'labels':'aa0f80a0ea21e8d30490acfb796e30dd471c1ea33f1f583b8c65a7872beba1de',
 'groups':'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f',
 'blind':'ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'}
def reserve():
    guard()
    require(shutil.disk_usage(target.parent).free>25*2**30,'D reserve')

def plan():
    history=Path('Reports/six-history-20261219')
    credits=json.loads(pinned(history/'credits.json',pins['credits']))
    pending=set(json.loads(pinned(history/'checks.json',pins['checks']))['versionsPending'])
    require(len(pending)==14 and pending=={t['key'] for t in credits if t['license'] in ('cc-by','cc-by-sa')},'scope')
    doc=json.loads(pinned(OUT/'groups.json',pins['groups']))
    pinned(PAGE,doc['page'])
    rows={r['key']:r for r in template(PAGE)[1]['rows']}
    blind={t['hash'] for t in json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),pins['blind']))['mapping']}
    require(len(blind)==92,'blind mapping')
    keep=[t for t in credits if t['key'] not in pending]
    require(len(keep)==716 and not conflicts(keep),'selection')
    split=dict.fromkeys(rows,'excluded')
    split.update({t['key']:t['side'] for t in keep})
    guard_split(doc,split)
    require(not any(pending.intersection(g) and set(g)-pending for g in doc['components']),'partial source group')
    return credits,pending,rows,blind

def assemble():
    reserve()
    credits,pending,rows,blind=plan()
    files={}
    records=[]
    stats={}
    excluded=[]
    nbytes=0
    def put(name,b):
        nonlocal nbytes
        nbytes+=len(b)
        require(nbytes<100*2**20 and name not in files,'size or path')
        file=target/name
        require(file.resolve().is_relative_to(target.resolve()) and not file.is_symlink(),name)
        save(file,b)
        files[name]=sha(b)
    require(not target.is_symlink() and target.resolve().parent==target.parent.resolve(),'target')
    with ZipFile(BytesIO(pinned(Path('Reports/six-sources-20261219/candidate-labels.zip'),pins['labels']))) as z:
        for i,t in enumerate(credits):
            if i%25==0:reserve()
            k=t['key']
            p,stem=k.split('/')
            side=t['side']
            r=rows[k]
            require(t['image']==r['image'] and not {t['image'],t['original']}&blind,k)
            if k in pending:
                require(side=='train' and p=='bugs' and [c for c,_ in r['gt']]==['Cockroach'],k)
                excluded.append(dict(key=k,side=side,group=t['group'],image=t['image'],license=t['license'],photo=t['photoPage']))
                continue
            require(re.fullmatch('[a-zA-Z0-9_.-]+',stem) and side in ('train','valid') and p in CLASSES,k)
            u=urlsplit(r['url'])
            src=Path(url2pathname(u.path))
            require(u.scheme=='file' and not u.netloc and src.suffix in ('.png','.jpg'),k)
            label=z.read(t['member'])
            require(sha(label)==t['label'],k)
            verify(label,r)
            name=f'{p}/{side}/images/{stem}{src.suffix}'
            put(name,pinned(src,t['image']))
            put(f'{p}/{side}/labels/{stem}.txt',label)
            records.append(dict(key=k,path=name,side=side,group=t['group'],boxes=t['boxes']))
    for p,names in CLASSES.items():
        put(p+'/data.yaml',('train: train/images\nval: valid/images\nnames: '+json.dumps(names)+'\n').encode())
        stats[p]={}
        for side in ('train','valid'):
            q=[rows[t['key']] for t in records if t['side']==side and t['key'].startswith(p+'/')]
            counts=Counter(c for r in q for c,_ in r['gt'])
            require(set(counts)==set(names),p)
            stats[p][side]=dict(images=len(q),empty=sum(not r['gt'] for r in q),classes=counts)
    require(len(files)==1438 and len(excluded)==14,'count')
    require(all(sha((target/n).read_bytes())==h for n,h in files.items()),'readback')
    actual={f.relative_to(target).as_posix() for f in target.rglob('*') if f.is_file()}
    caches={f'{p}/{s}/labels.cache' for p in CLASSES for s in ['train','valid']}
    require(set(files)==actual-caches,'extra files')
    manifest=dict(approved=False,training_started=False,pins=pins,stats=stats,files=files,
        bytes=nbytes,records=records,excluded=excluded,classes=CLASSES)
    save(report/'manifest.json',canonical(manifest))
    print(nbytes,sha(canonical(manifest)),Counter(t['side'] for t in records))
if __name__=='__main__':assemble()
