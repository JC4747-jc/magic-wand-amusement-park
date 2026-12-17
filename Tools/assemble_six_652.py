"""Append a pinned indoor development delta without modifying R1 or reading test pixels."""
import hashlib,json,shutil
from pathlib import Path
from zipfile import ZipFile,ZipInfo

root=Path('.codex-tmp/yolo-training')
report=Path('Reports/plant-interior-20261218')
source=root/'six-dev-644-r1-20261218.zip'
target=root/'six-dev-652-20261218.zip'
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok,why):
    if not ok:raise ValueError(why)
def main():
    if not __debug__:raise RuntimeError('Enable assertions')
    pin=digest(source)
    check(pin=='fda3e76d53f1b3e520af30628916414bcd571d75f00bc9053c42033d21d226cd','R1')
    audit=report/'audit.json'
    check(digest(audit)=='3125825d024ccd79f773ed1075230911222f2580901fbb2c2c1df0b472e03269','audit')
    doc=json.loads(audit.read_bytes())
    check(doc['conflicts']==[] and digest(report/'labels.zip')==doc['labels'],'delta')
    files={}
    small=[]
    with ZipFile(report/'labels.zip') as z:
        rows=json.loads(z.read('plant-interior-20261218.json'))['records']
        for r in rows:
            key='interior-'+r['id']
            img=Path(r['path']).resolve()
            check(img.is_relative_to(root.resolve()) and digest(img)==r['sha256'],key)
            files['plant/train/images/'+key+'.jpg']=img.read_bytes()
            label='plant/train/labels/'+key+'.txt'
            files[label]=z.read(label)
            for line,box in zip(files[label].decode().splitlines(),r['boxes'],strict=True):
                c,x,y,a,b=map(float,line.split())
                w,h=r['size']
                check(c==0 and [round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]==box[1:],key)
                if min(a*w,b*h)*640/max(w,h)<48:small.append(key)
    check(len(files)==16 and len(set(r['sha256'] for r in rows))==8,'duplicates')
    with ZipFile(source) as z:
        check(len(z.namelist())==len(set(z.namelist()))==1294 and not set(files).intersection(z.namelist()),'base')
        check(not any('/test/' in k for k in z.namelist()),'test')
        check(not {sha(z.read(k)) for k in z.namelist() if '/images/' in k}.intersection(r['sha256'] for r in rows),'image reuse')
        if not target.exists():
            check(shutil.disk_usage(root).free>20*1024**3,'disk')
            tmp=target.with_suffix('.part')
            with ZipFile(tmp,'x') as dst:
                for k in sorted(set(z.namelist())|files.keys()):
                    dst.writestr(ZipInfo(k),files[k] if k in files else z.read(k))
        else:tmp=target
        with ZipFile(tmp) as t:
            check(len(t.namelist())==1310 and set(t.namelist())==set(z.namelist())|files.keys() and t.testzip() is None,'members')
            for k in t.namelist():check(t.read(k)==(files[k] if k in files else z.read(k)),k)
            stats={}
            for split in ('train','valid'):
                images=[k for k in t.namelist() if '/'+split+'/images/' in k]
                labels=[k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt' for k in images]
                counts=[len(t.read(k).splitlines()) for k in labels]
                stats[split]=[len(images),sum(counts),counts.count(0)]
            check(stats['train'][:2]==[556,634] and stats['valid'][:2]==[96,135],stats)
        if tmp!=target:tmp.rename(target)
    summary=dict(source=pin,archive=digest(target),sha256={k:sha(b) for k,b in files.items()},small=small,stats=stats,training_approved=False,independent_review=False)
    record=report/'merged.json'
    data=(json.dumps(summary,indent=2)+'\n').encode()
    if not record.exists():record.write_bytes(data)
    check(record.read_bytes()==data,'output drift')
    print(stats,small,digest(target))
if __name__=='__main__':main()
