import cv2, numpy as np, hashlib, zipfile, json, random, collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

root=Path('Find lighter')
out=root/'audit_khnh'
out.mkdir(exist_ok=True)
z=zipfile.ZipFile(root/'Khnh_v8_source.zip')
names=sorted(n for n in z.namelist() if '/images/' in n)
old=list((root/'detect_merged_v7_korek').glob('*/images/*'))
cv2.setNumThreads(1)
def read(n):
    new=isinstance(n,str)
    raw=z.read(n) if new else n.read_bytes()
    im=cv2.imdecode(np.frombuffer(raw,np.uint8),1)
    r=dict(name=str(n),boxes=[],issues=[])
    if im is None:
        r['issues'].append('decode')
        return r
    h,w=im.shape[:2]
    a=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(9,8),interpolation=cv2.INTER_AREA)
    r.update(size=[w,h],sha=hashlib.sha256(im).hexdigest(),dh=int.from_bytes(np.packbits(a[:,1:]>a[:,:-1]).tobytes(),'big'))
    if new:
        lab=n.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
        if lab not in z.NameToInfo: r['issues'].append('missing')
        else:
            for l in z.read(lab).splitlines():
                if not l.strip(): continue
                try:
                    c,x,y,b,d=map(float,l.split())
                    if not (c==0 and b>0 and d>0 and x-b/2>=-1e-5 and y-d/2>=-1e-5 and x+b/2<=1.00001 and y+d/2<=1.00001): raise ValueError()
                    r['boxes'].append([x,y,b,d])
                except ValueError: r['issues'].append('invalid_or_polygon')
        if not r['boxes'] and not r['issues']: r['issues'].append('empty')
    return r
with ThreadPoolExecutor(6) as pool:
    base=list(pool.map(read,old))
    rows=list(pool.map(read,names))
seen={r['sha']:r['name'] for r in base if 'sha' in r}
hashes=[(r['dh'],r['name']) for r in base if 'dh' in r]
for r in rows:
    if 'sha' not in r: continue
    match=seen.get(r['sha'])
    if match: r['issues'].append('exact_old' if match.startswith('Find') else 'exact_internal')
    seen.setdefault(r['sha'],r['name'])
    dh=r['dh']
    near=[n for h,n in hashes if (h^dh).bit_count()<=4]
    r['near_old']=next((n for n in near if n.startswith('Find')),None)
    r['near_cross']=next((n for n in near if not n.startswith('Find') and n.split('/')[0]!=r['name'].split('/')[0]),None)
    hashes.append((dh,r['name']))
(out/'audit.json').write_text(json.dumps(rows,indent=1))
print(len(base),len(rows),collections.Counter(i for r in rows for i in r['issues']),sum(bool(r.get('near_old')) for r in rows),sum(bool(r.get('near_cross')) for r in rows))
for kind in ['positive','empty']:
    group=[r for r in rows if (bool(r['boxes']) if kind=='positive' else 'empty' in r['issues'])]
    sheet=np.zeros((720,1080,3),np.uint8)
    for i,r in enumerate(random.Random(42).sample(group,min(len(group),36))):
        im=cv2.resize(cv2.imdecode(np.frombuffer(z.read(r['name']),np.uint8),1),(180,120))
        for x,y,w,h in r['boxes']:
            cv2.rectangle(im,(int((x-w/2)*180),int((y-h/2)*120)),(int((x+w/2)*180),int((y+h/2)*120)),(0,0,255),2)
        j,k=divmod(i,6)
        sheet[j*120:j*120+120,k*180:k*180+180]=im
    cv2.imwrite(str(out/(kind+'.jpg')),sheet)
