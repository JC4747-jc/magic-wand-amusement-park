"""Cross-batch source isolation for the R2 development set, without test pixels."""
from lock_six_test_20261218 import aliases,perceptual,ImageOps
from assemble_six_r2 import DST,REPORT,require,digest,sha,Path,ZipFile,BytesIO,Image,json,Counter
import re,unicodedata
from collections import defaultdict
from urllib.parse import unquote

BASE=Path('Reports/six-active-20261218/index.json')
LOCK=Path('Reports/six-test-lock-20261218/test.json')
OUT=Path('Reports/six-r2-groups-20261218/check.json')
AUG=('confusers','distance','statue-rider','statue-pose','statue-pack','plant-interior','pet-room-occlusion')
def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',unquote(s)).casefold())

def tokens(row,meta):
    raw=aliases(row,meta)|set(row.get('aliases',[]))
    raw.update('author-name:'+meta[k] for k in ('author_name','author') if meta.get(k))
    result={'id:'+row['id']}
    for k in ('source_sha256','image_sha256'):
        if row.get(k):result.add('sha:'+row[k])
    for a in raw:
        if not a:continue
        result.add('group:'+a)
        if a.startswith(('commons:','author-name:','name:','flickr:')):
            v=norm(a.split(':',1)[1].split(' from ')[0])
            if v:result.add('author:'+v)
        if a.startswith('page:'):result.add('url:'+norm(a[5:]))
    return result

def audit(*, include_index=False):
    pins={}
    def read(p):
        b=p.read_bytes()
        pins[p.as_posix()]=sha(b)
        return json.loads(b)
    idx=read(BASE)
    locked=read(LOCK)['records']
    require(pins[str(BASE.as_posix())]=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740','active')
    require(pins[LOCK.as_posix()]=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','lock')
    require(digest(REPORT)=='a3aca8b174dba750a86f3796c562709aaf97027292e67f3d062031b570d4a1bb','report')
    dev=digest(DST)
    require(dev==read(REPORT)['sha256'],'archive')
    require(len(locked)==90 and {r['image']:r['image_sha256'] for r in locked}=={r['image']:r['image_sha256'] for r in idx['records'] if r['split']=='test'},'lock membership')
    active={r['image']:r for r in idx['records'] if r['split']!='test'}
    extra={}
    for b in AUG:
        for m in read(Path('TrainingData/'+b+'-20261218.json'))['records']:
            require(m['sha256'] not in extra,b)
            extra[m['sha256']]=m
    require(len(extra)==76,'delta')
    groups=defaultdict(list)
    catalog={}
    history=idx['legacy_not_exported']
    require(len(history)==94,'legacy')
    for side,items in [('test',locked),('legacy',history)]:
        for r in items:
            for t in tokens(r,{}):groups[t].append((side,r['id']))
    ph=defaultdict(list)
    with ZipFile(DST) as z:
        for k in sorted(n for n in z.namelist() if '/images/' in n):
            raw=z.read(k)
            h=sha(raw)
            profile,side,_,name=k.split('/')
            meta={}
            if k in active:
                r=active.pop(k)
                require(h==r['image_sha256'] and side==r['split'],k)
                if r.get('batch'):
                    b=r['batch']
                    if b not in catalog:
                        path,=Path('TrainingData').glob(b+'-2026121?.json')
                        catalog[b]=read(path)['records']
                    matches=[m for m in catalog[b] if r['id'] in (m.get('key'),m.get('image_id'))]
                    if matches:meta,=matches
                    else:
                        require(b=='plant-near' and r['id'] in ('3f26f78e96430d20','133667cd04b760e7'),k)
                        with ZipFile(DST.with_name('six-active-20261218.zip')) as src:
                            credits=src.read('plant/sources/plant-near-ATTRIBUTION.txt')
                        pins['plant-near-ATTRIBUTION.txt']=sha(credits)
                        part=next(l for l in credits.decode().splitlines() if l.startswith(r['id']+' | ')).split(' | ')
                        meta=dict(author=part[-3],source_page=part[-2])
            else:
                meta=extra.pop(h)
                require(side=='train' and name.endswith('-'+str(meta['id'])+'.jpg') and meta.get('profile','statue')==profile,k)
                r=dict(id='commons-'+str(meta['id']),image_sha256=h)
            ts=tokens(r,meta)
            require(any(t.startswith('group:') for t in ts),k)
            im=Image.open(BytesIO(raw)).convert('RGB')
            for pic in (im,ImageOps.mirror(im)):ts.add('pixels:'+sha(pic.tobytes()))
            if meta.get('content_rect') and meta.get('camera_sha256')==h:
                x,y,w,d=meta['content_rect']
                im=im.crop((x,y,x+w,y+d))
            key=profile+'/'+Path(k).stem
            ph[side].append((key,perceptual(im),perceptual(ImageOps.mirror(im))))
            for t in ts:groups[t].append((side,key))
    require(not extra and {a['id'] for a in active.values()}=={'geo-3091048','f135a27fc2b4ae83'},'coverage')
    hits=[]
    for t,items in sorted(groups.items()):
        sides={s for s,k in items}
        if len(sides)>1 and sides&{'train','valid'}:hits.append([t,sorted(items)])
    near=[]
    distances=Counter()
    for ka,a,b in ph['train']:
        for kb,c,d in ph['valid']:
            v=min((x^y).bit_count() for x in (a,b) for y in (c,d))
            distances[v]+=1
            if v<=7:near.append([ka,kb,v])
    require(len(ph['train'])==554 and len(ph['valid'])==96,'split')
    if include_index:
        require(not hits,'existing source conflicts')
        return groups,ph
    return dict(archive=dev,pins=pins,counts=dict(train=554,valid=96,test_metadata=90,legacy_metadata=94),
                group_hits=hits,similar=near,histogram=dict(distances),comparisons=sum(distances.values()),
                independent_review=False,training_approved=False)

if __name__=='__main__':
    result=audit()
    require(not result['group_hits'],'source collision')
    require(sorted(result['similar'])==[['bugs/inat-photo-'+k,'bugs/commons-15772326',6] for k in ('733186495','744462912')],'recheck similarities')
    data=json.dumps(result,sort_keys=True,indent=2).encode()+b'\n'
    OUT.parent.mkdir(exist_ok=True)
    if not OUT.exists():
        with OUT.open('xb') as f:f.write(data)
    require(OUT.read_bytes()==data,'report drift')
    print(sha(data),result['comparisons'])

