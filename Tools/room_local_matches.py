"""Local ORB comparison for nine furniture additions against the room development pool."""
import hashlib,json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import cv2 as cv
import numpy as np

if not __debug__: raise RuntimeError('Assertions required')
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
root=Path('.codex-tmp/yolo-training')
out=Path('.codex-tmp/room-local')
out.mkdir(exist_ok=True)
def sha(raw): return hashlib.sha256(raw).hexdigest()
manifest=Path('Reports/six-review-674-20261218/coverage.json').read_bytes()
assert sha(manifest)=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
inventory=json.loads(manifest)
rows={r['key']:r for r in inventory['rows'] if r['key'].startswith('room/')}
roles=Counter(r['role'] for r in rows.values())
orb=cv.ORB_create(nfeatures=650,edgeThreshold=15,fastThreshold=12)
matcher=cv.BFMatcher(cv.NORM_HAMMING)
def describe(im):
    points,d=orb.detectAndCompute(im,None)
    assert d is not None and len(d)>1
    return np.float32([p.pt for p in points]),d
def match(a,b):
    x,u=a
    y,v=b
    def good(l,r):
        return {m.queryIdx:m.trainIdx for m,n in matcher.knnMatch(l,r,k=2) if m.distance<.79*n.distance}
    forward=good(u,v)
    back=good(v,u)
    pairs=[(i,j) for i,j in forward.items() if back.get(j)==i]
    if len(pairs)<4:return [0,0,len(pairs)]
    p,q=map(np.array,zip(*pairs))
    cv.setRNGSeed(31)
    mat,inside=cv.estimateAffinePartial2D(x[p],y[q],method=cv.RANSAC,ransacReprojThreshold=4)
    if mat is None:return [0,0,len(pairs)]
    pts=x[p][inside.ravel().astype(bool)]
    return [len(pts),round(cv.contourArea(cv.convexHull(pts))),len(pairs)]
features={}
adds={}
controls={}
def add(key,raw):
    assert key not in features and rows[key]['image']==sha(raw)
    im=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_GRAYSCALE|cv.IMREAD_IGNORE_ORIENTATION)
    if max(im.shape)>640:
        f=640/max(im.shape)
        im=cv.resize(im,None,fx=f,fy=f,interpolation=cv.INTER_AREA)
    features[key]=describe(im)
    if rows[key]['role']=='added':
        adds[key]=describe(cv.flip(im,1))
        h,w=im.shape
        crop=im[h//8:-h//8,w//8:-w//8]
        controls[key]=match(features[key],describe(cv.resize(crop,None,fx=.85,fy=.85)))
        assert controls[key][0]>=12
with ZipFile(root/'room-dev-bunks-20261218.zip') as z:
    for k in sorted(z.namelist()):
        if '/images/' not in k:continue
        key='room/'+Path(k).stem
        assert rows[key]['role']==('added' if 'bunks-' in k else k.split('/')[1])
        label=k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
        assert sha(z.read(label))==rows[key]['label']
        add(key,z.read(k))
for p in ['TrainingData/overlap-stress-20261218.json','TrainingData/room-twins-20261218.json']:
    raw=Path(p).read_bytes()
    assert sha(raw)==inventory['inputs'][p]
    for r in json.loads(raw)['records']:
        if r.get('profile','room')=='room':add('room/probe-'+str(r['id']),Path(r['path']).read_bytes())
assert features.keys()==rows.keys() and len(adds)==9
pairs=[]
for a in sorted(adds):
    for b in sorted(features):
        if b in adds and b<=a:continue
        best=max((match(desc,features[b]),mirror) for desc,mirror in [(features[a],False),(adds[a],True)])
        pairs.append([a,b,*best])
assert len(pairs)==9*(len(rows)-9)+36
pairs.sort(key=lambda r:r[2],reverse=True)
result=dict(coverage=sha(manifest),opencv=cv.__version__,roles=roles,controls=controls,pairs=pairs)
(out/'matches.json').write_bytes(json.dumps(result,separators=(',',':')).encode())
print(roles,len(pairs),min(controls.values()),pairs[:4])
