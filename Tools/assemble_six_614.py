"""Join three pinned local archives without reading test pixels or modifying input files."""
from six_review import sha,read,Path,json,base
from zipfile import ZipFile,ZipInfo
from collections import Counter,defaultdict
from contextlib import ExitStack
from PIL import Image
import io,hashlib,unicodedata,re,shutil

out=Path('Reports/six-614-20261218')
archive=base/'six-dev-614-20261218.zip'
def norm(k):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',k.split(':')[-1].split(' from ')[0]).casefold())

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    queue=read(Path('Reports/six-review-20261218/queue.json'),'596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722')
    delta=read(Path('Reports/review-occlusion-20261218/delta.json'),'0ea4559af62f369185b38510fb5e6086d7161fcb0fc70a99f80002a312f03f12')
    lock=read(Path('Reports/six-test-lock-20261218/test.json'),'69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
    diag=read(Path('TrainingData/isolated-groups-20261218.json'),'6419bc4d55833ed6048bf2b38eed24292b282db83f13c89c4b76502af53af668')
    hashes=dict(queue['sources'],**{'pet-room-occlusion-dev':'1ef457d54680c731b96cc2dd3481f883aa39e5d70e6e0ec3bf1c543d8b9bca35'})
    index={}
    groups=defaultdict(set)
    seen=set()
    counts=defaultdict(Counter)
    totals=defaultdict(Counter)
    sources=defaultdict(set)
    def record(split,profile,classes,image,keys):
        assert image not in seen
        seen.add(image)
        tokens=[norm(k) for k in keys if norm(k)]
        assert tokens
        for t in tokens:groups[t].add(split)
        totals[split]['images']+=1
        totals[split]['boxes']+=len(classes)
        totals[split]['backgrounds']+=int(not classes)
        for c,b in Counter(classes).items():
            assert c in lock['names'][profile]
            counts[c][split+'_images']+=1
            counts[c][split+'_boxes']+=b
            sources[c,split].add(tokens[0])
    for r in lock['records']:
        record('test',r['profile'],r['classes'],r['image_sha256'],[r['source_group'],r['author']])
    for r in diag['records']:
        record('diagnostic',r['profile'],[b[0] for b in r['boxes']],r['sha256'],[r['author']])
    files={}
    with ExitStack() as stack:
        for key,pin in hashes.items():
            path=base/(key+'-20261218.zip')
            with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==pin
            z=stack.enter_context(ZipFile(path))
            for name in z.namelist():
                assert name.split('/')[0] in lock['names'] and '..' not in name
                if name in files:
                    assert files[name].read(name)==z.read(name)
                else:files[name]=z
        for n,names in lock['names'].items():
            cfg=n+'/data.yaml'
            assert files[cfg].read(cfg).decode()==f'train: train/images\nval: valid/images\nnames: {json.dumps(names)}\n'
        used={n+'/data.yaml' for n in lock['names']}
        images={Path(k).with_suffix('').as_posix():k for k in files if '/images/' in k}
        for r in queue['queue']+delta['added']:
            n=r['profile']
            k=r['key'].split('/')[1]
            split={'candidate':'train','valid':'valid','train':'train'}[r['split']]
            img=images[f'{n}/{split}/images/{k}']
            lab=f'{n}/{split}/labels/{k}.txt'
            assert img not in used and lab not in used
            used.update((img,lab))
            data=files[img].read(img)
            label=files[lab].read(lab)
            assert sha(data)==r['image'] and sha(label)==r['label']
            im=Image.open(io.BytesIO(data))
            im.verify()
            w,h=r['size']
            assert im.size==(w,h)
            lines=label.splitlines()
            assert len(lines)==len(set(lines))==len(r['gt'])
            for line,(c,box) in zip(lines,r['gt']):
                i,x,y,a,b=map(float,line.split())
                assert i==lock['names'][n].index(c) and a>0 and b>0
                rect=[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]
                assert all(-.01<=v<=lim+.01 and abs(v-ref)<.01 for v,ref,lim in zip(rect,box,[w,h,w,h]))
            record(split,n,[c for c,_ in r['gt']],r['image'],r['source'].split(' | '))
            index[img]=dict(label=lab,sha256=r['image'],label_sha256=r['label'],source=r['source'],origin=r['split'])
        assert used==set(files) and len(used)==1234 and len(index)==614
        assert len(counts)==12 and not any(len(v)>1 for v in groups.values())
        for c,row in counts.items():
            for split in ('train','valid','test'):
                row[split+'_source_keys']=len(sources[c,split])
                assert row[split+'_source_keys']>0
        assert [totals[s]['images'] for s in ('train','valid','test','diagnostic')]==[518,96,90,16]
        assert totals['train']['boxes']+totals['valid']['boxes']==730
        assert shutil.disk_usage(base).free>20*1024**3
        if not archive.exists():
            temp=archive.with_suffix('.partial')
            with ZipFile(temp,'x') as dest:
                for k in sorted(files):dest.writestr(ZipInfo(k),files[k].read(k))
            temp.rename(archive)
        with ZipFile(archive) as saved:
            assert saved.namelist()==sorted(files) and all(saved.read(k)==files[k].read(k) for k in files)
    with archive.open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
    report=dict(parent='e9d5bd1d4bb3b06771387e78128d7fe8c9cb977b',archive=pin,bytes=archive.stat().st_size,
        inputs=hashes,totals=totals,classes=counts,profiles=lock['names'],images=index,
        independent_review=False,training_approved=False,deployment=False)
    out.mkdir(exist_ok=True,parents=True)
    (out/'catalog.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(pin,totals)
    for c,r in counts.items():print(c,*[(r[s+'_images'],r[s+'_boxes'],r[s+'_source_keys']) for s in ('train','valid','test')])
if __name__=='__main__':main()
