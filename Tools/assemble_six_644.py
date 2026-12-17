"""Join the pinned 624 archive with the confuser batch without reading test pixels or modifying input files."""
from six_review import sha,read,Path,json,base
from zipfile import ZipFile,ZipInfo
from collections import Counter,defaultdict
from contextlib import ExitStack
from PIL import Image
import io,hashlib,unicodedata,re,shutil

out=Path('Reports/six-644-20261218')
archive=base/'six-dev-644-20261218.zip'
def norm(k):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',k.split(':')[-1].split(' from ')[0]).casefold())

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    queue=read(Path('Reports/six-review-20261218/queue.json'),'596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722')
    delta=read(Path('Reports/review-occlusion-20261218/delta.json'),'0ea4559af62f369185b38510fb5e6086d7161fcb0fc70a99f80002a312f03f12')
    lock=read(Path('Reports/six-test-lock-20261218/test.json'),'69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
    diag=read(Path('TrainingData/isolated-groups-20261218.json'),'6419bc4d55833ed6048bf2b38eed24292b282db83f13c89c4b76502af53af668')
    trio=read(Path('TrainingData/trio-20261218.json'),'3b05851e875f77bf9d6b63d5e2199ea1fcb79b2665328ebbd8a86c1a51399611')
    prev=read(Path('Reports/six-624-20261218/catalog.json'),'f360b01b0c346928d43d8be9ff58e01665da4e546ce62d05fe294c72779d3353')
    neg=read(Path('TrainingData/negatives-20261218.json'),'0cc90ffd8e8b3aa6f2680472a25f0c19665dfc94a500a9baef6bc0e26008d21e')
    extra=Path('Reports/confusers-20261218')
    distance=read(Path('Reports/distance-20261218/delta.json'),'a3ce85738bc0c974a49bd82ac5c2883496ff0712756d37eba65cdafe701459d2')
    current=read(extra/'delta.json','548e00de2d384508e8cc54fb931100efe554a199eb7e9477bef906b7cf8f6734')
    audit=read(extra/'audit.json','7f27f1d896e7e329c6569a69e468ccacc8544d876253f01638b9ccc56abf40fd')
    assert not audit['conflicts'] and not audit['training_approved']
    assert audit['lock']==sha(Path('Reports/six-test-lock-20261218/test.json').read_bytes())
    assert sha((extra/'labels.zip').read_bytes())==audit['labels']
    manifest=read(Path('TrainingData/confusers-20261218.json'),audit['manifest'])
    hashes={'six-dev-624':prev['archive']}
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
    for r in diag['records']+trio['records']+neg['records']:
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
        batch=io.BytesIO()
        with ZipFile(extra/'labels.zip') as labels, ZipFile(batch,'w') as added:
            for row,r in zip(current['added'],manifest['records'],strict=True):
                n=r['profile']
                k='confuser-'+r['id']
                assert row['key']==n+'/'+k and row['source']==r['author']
                assert row['split']=='candidate' and row['image']==r['sha256']
                assert [[c,*b] for c,b in row['gt']]==r['boxes']
                path=Path(r['path']).resolve()
                assert path.is_relative_to(base.resolve())
                lab=n+'/train/labels/'+k+'.txt'
                added.writestr(lab,labels.read(lab))
                added.writestr(n+'/train/images/'+k+'.jpg',path.read_bytes())
                assert labels.read(n+'/data.yaml')==files[n+'/data.yaml'].read(n+'/data.yaml')
        add=stack.enter_context(ZipFile(batch))
        assert len(add.namelist())==40 and set(add.namelist()).isdisjoint(files)
        files.update(dict.fromkeys(add.namelist(),add))
        for n,names in lock['names'].items():
            cfg=n+'/data.yaml'
            assert files[cfg].read(cfg).decode()==f'train: train/images\nval: valid/images\nnames: {json.dumps(names)}\n'
        used={n+'/data.yaml' for n in lock['names']}
        images={Path(k).with_suffix('').as_posix():k for k in files if '/images/' in k}
        for r in queue['queue']+delta['added']+distance['added']+current['added']:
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
        assert used==set(files) and len(used)==1294 and len(index)==644
        assert all(index[k]==v for k,v in prev['images'].items())
        conflicts={k:sorted(v) for k,v in groups.items() if len(v)>1}
        assert len(counts)==12 and not conflicts,conflicts
        for c,row in counts.items():
            for split in ('train','valid','test'):
                row[split+'_source_keys']=len(sources[c,split])
                assert row[split+'_source_keys']>0
        assert [totals[s]['images'] for s in ('train','valid','test','diagnostic')]==[548,96,90,44]
        assert totals['train']['boxes']+totals['valid']['boxes']==758
        assert shutil.disk_usage(base).free>20*1024**3
        if not archive.exists():
            temp=archive.with_suffix('.partial')
            with ZipFile(temp,'x') as dest:
                for k in sorted(files):dest.writestr(ZipInfo(k),files[k].read(k))
            temp.rename(archive)
        with ZipFile(archive) as saved:
            assert saved.namelist()==sorted(files) and all(saved.read(k)==files[k].read(k) for k in files)
    with archive.open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
    report=dict(parent='32a1b0bd76f49372e0bd420416976be5e028c1a7',archive=pin,bytes=archive.stat().st_size,
        inputs=dict(hashes,confusers_manifest=audit["manifest"],confusers_labels=audit["labels"]),collisions=conflicts,totals=totals,classes=counts,profiles=lock['names'],images=index,
        independent_review=False,training_approved=False,deployment=False)
    out.mkdir(exist_ok=True,parents=True)
    (out/'catalog.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(pin,totals)
    for c,r in counts.items():print(c,*[(r[s+'_images'],r[s+'_boxes'],r[s+'_source_keys']) for s in ('train','valid','test')])
if __name__=='__main__':main()


