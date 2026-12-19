"""Compare decoder orientation and exercise the label and split rejection paths."""
from six_inventory import (report,canonical,save,Path,json,template,PAGE,OUT,url2pathname,
    urlsplit,Image,encode,verify,guard_split,require,guard,digest,sha,ZipFile,Counter)
import warnings,cv2,numpy as np
cv2.setNumThreads(1)
guard()
rows=template(PAGE)[1]['rows']
doc=json.loads((OUT/'groups.json').read_bytes())
index=json.loads((report/'index.json').read_bytes())
require(digest(report/'labels.zip')==index['labels'],'zip')
warnings_seen={}
compared=0
with ZipFile(report/'labels.zip') as z,ZipFile(Path('.codex-tmp/yolo-training/six-dev-650-r2-20261218.zip')) as old:
    for r,x in zip(sorted(rows,key=lambda a:a['key']),index['records'],strict=True):
        key=r['key']
        require(key==x['key'],key)
        raw=z.read(x['member'])
        require(sha(raw)==x['sha256'],key)
        verify(raw,r)
        if x['prior'] and r.get('change') not in ('foot','bounds'):
            p,k=key.split('/')
            # Compare the old unrounded values before applying the new bounds check.
            prior=old.read(p+'/'+r['role']+'/labels/'+k+'.txt')
            w,h=r['size']
            for line,(c,bbox) in zip(prior.splitlines(),r['gt'],strict=True):
                a,x0,y0,u,v=map(float,line.split())
                require(index['classes'][p].index(c)==a,key)
                edges=[(x0-u/2)*w,(y0-v/2)*h,(x0+u/2)*w,(y0+v/2)*h]
                if key=='room/2b2c4fe6d63a13e4':
                    require(list(map(round,edges))==bbox,key)
                else:
                    require(max(abs(i-j) for i,j in zip(edges,bbox))<.000021,key)
            compared+=1
        if key in ('statue/met-255392','statue/met-253573'):
            path=Path(url2pathname(urlsplit(r['url']).path))
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter('always')
                with Image.open(path) as im:
                    im.getexif()
                    a=np.asarray(im.convert('RGB'))
                b=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
                require(a.shape==b.shape,key)
                error=float(np.mean(cv2.absdiff(a,cv2.cvtColor(b,cv2.COLOR_BGR2RGB))))
                require(error<2,key)
                warnings_seen[key]=dict(error=error,warnings=[str(w.message) for w in ws])
require(compared==646 and len(warnings_seen)==2,'comparison')
s={'profile':'bugs','size':[640,480],'key':'test','gt':[['Cockroach',[0,0,640,480]]]}
rejected=[]
for name,fn in [
    ('out',lambda:encode(dict(s,gt=[['Cockroach',[-0.01,0,640,480]]]))),
    ('duplicate',lambda:encode(dict(s,gt=s['gt']*2))),
    ('class',lambda:verify(b'1 0.5 0.5 1 1',s)),
    ('missing',lambda:verify(b'',s)),
    ('shift',lambda:verify(b'0 0.5 0.5 0.999 1',s)),
    ('train leak',lambda:guard_split(doc,{**doc['splits'],'bugs/inat-photo-615491416':'train'})),
    ('valid leak',lambda:guard_split(doc,{**doc['splits'],'bugs/inat-photo-720927366':'valid'}))]:
    try:fn()
    except ValueError:rejected.append(name)
    else:raise AssertionError(name)
result=dict(approved=False,decoders=warnings_seen,r2WithinTolerance=compared-1,
            r2PixelRounded='room/2b2c4fe6d63a13e4',rejected=rejected,
            index=digest(report/'index.json'),summary=digest(report/'summary.json'))
print(result)
save(report/'checks.json',canonical(result))
