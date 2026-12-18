"""Offline selection from public annotations. Never score or display candidate images."""
from audit_review_sources import audit, aliases, require, Path, json, re
import hashlib
from PIL import ImageOps
from collections import defaultdict, Counter
from PIL import Image
import csv, shutil, time, ctypes, subprocess, io, sys

def sha(data):
    return hashlib.sha256(data).hexdigest()

def difference_hash(image):
    v=ImageOps.grayscale(image).resize((9,8),Image.Resampling.LANCZOS).get_flattened_data()
    return sum((v[j]>v[j+1])<<(y*8+x) for y in range(8) for x in range(8) for j in [y*9+x])

def download(url,maximum):
    return subprocess.run(['curl.exe','--silent','--show-error','--fail','--location','--max-redirs','4',
                           '--proto','=https','--proto-redir','=https','--connect-timeout','6','--max-time','13',
                           '--max-filesize',str(maximum),url],capture_output=True,timeout=16,check=True).stdout

root=Path('.codex-tmp/yolo-training')
out=root/'six-open-intake-20261218'
ids=['/m/01mzpv','/m/02crq1','/m/03ssj5','/m/0h8n5zk','/m/03fp41']
pins={'boxes':'fe22e579b9453875601576859d14ef3304058165de139c66b725e599202bd7b1',
      'images':'de55c6b8cbda32a79f4a20f28572d54e9c49d527a4006725675764074a51a36d'}
def guard():
    mem=(ctypes.c_ulonglong*8)()
    mem[0]=64
    require(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)) and mem[2]>3*2**30
            and shutil.disk_usage(root).free>20*2**30,'resource reserve')

def source(kind):
    p=root/'source-metadata'/('openimages-test-'+kind+'.csv')
    require(sha(p.read_bytes())==pins[kind],p)
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.reader(f)

def select(reserved):
    guard()
    ref=Path('Reports/review-sources-20261218/audit.json').read_bytes()
    require(sha(ref)=='626b2065af1a34bd6d83d20c40a95500da3c730477f90375f84e43f3c3660c41'
            and audit(reserved)==json.loads(ref),'source inventory')
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    boxes=defaultdict(list)
    for i,b in enumerate(source('boxes')):
        k,_,tag,conf=b[:4]
        if tag=='/m/01g317': skip.add(k)
        if tag not in ids or k in skip:continue
        x,X,y,Y=map(float,b[4:8])
        if conf!='1' or '1' in b[10:] or not (0<=x<X<=1 and 0<=y<Y<=1 and min(X-x,Y-y)>.025):
            skip.add(k)
            continue
        boxes[k].append([ids.index(tag),i,x,X,y,Y])
    pool=[]
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or k not in boxes or subset!='test' or row[-1]!='0.0':continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        tokens=aliases(['name:'+name,'flickr:'+account.rstrip('/').split('/')[-1],page])|{'id:'+k}
        tags=[b[0] for b in boxes[k]]
        if tokens & reserved or (4 in tags and len(set(tags))>1):continue
        pool.append((dict(id=k,page=page,license=lic,account=account,author=name,boxes=boxes[k]),tokens))
    return sorted(pool,key=lambda p:(-min(4,len(p[0]['boxes'])),p[0]['id']))

def label(r):
    lines=[]
    for c,i,x,X,y,Y in r['boxes']:
        lines.append(f'{c%4} {(x+X)/2:.9f} {(y+Y)/2:.9f} {X-x:.9f} {Y-y:.9f}')
    return ('\n'.join(lines)+'\n').encode()

def main():
    reserved=set()
    pool=select(reserved)
    print('pool',Counter(b[0] for r,_ in pool for b in r['boxes']))
    if '--fetch' not in sys.argv:return
    out.mkdir(exist_ok=False)
    report=dict(pins=pins,approved=False,records=[],errors={})
    start=time.monotonic()
    quota=[11,6,7,7,6]
    seen=set()
    hashes=[]
    total=0
    while len(seen)<65 and sum(quota)>0 and time.monotonic()-start<170 and total<30*2**20:
        guard()
        target=next((c for c in [3,4,1,2,0] if quota[c] and any(r['id'] not in seen and not t&reserved and
                    c in [b[0] for b in r['boxes']] for r,t in pool)),None)
        if target is None:break
        r,t=next((r,t) for r,t in pool if r['id'] not in seen and not t&reserved and target in [b[0] for b in r['boxes']])
        k=r['id']
        seen.add(k)
        url=f'https://open-images-dataset.s3.amazonaws.com/test/{k}.jpg'
        try:
            data=download(url,min(2*2**20,30*2**20-total))
            total+=len(data)
            with Image.open(io.BytesIO(data)) as im:
                if im.format!='JPEG' or max(im.size)>4096 or im.getexif().get(274,1)!=1:raise ValueError('format')
                dh=difference_hash(im)
                if any((dh^v).bit_count()<=5 for v in hashes) or 'sha:'+sha(data) in reserved:raise ValueError('duplicate')
                r.update(size=im.size,url=url,sha256=sha(data),label_sha256=sha(label(r)))
            folder=out/('plant' if target==4 else 'room')
            for sub,suffix,blob in [('images','.jpg',data),('labels','.txt',label(r))]:
                (folder/sub).mkdir(parents=True,exist_ok=True)
                (folder/sub/(k+suffix)).write_bytes(blob)
            hashes.append(dh)
            reserved.update(t)
            report['records'].append(r)
            for c in set(b[0] for b in r['boxes']):quota[c]=max(0,quota[c]-1)
        except (ValueError,subprocess.SubprocessError,Image.UnidentifiedImageError) as e:
            report['errors'][k]=type(e).__name__+str(getattr(e,'returncode',''))
        (out/'intake.json').write_text(json.dumps(report,indent=2),'utf8')
        print(len(seen),len(hashes),quota,total,Counter(report['errors'].values()))
if __name__=='__main__':main()
