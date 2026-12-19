"""Furniture contrasts from cached Commons and Open Images validation sources."""
from office_collect import pool as prior
from sofa_field import root,Path,json,pinned,require,collect_batch,sys,html,re,digest,sources
from label_tree_detail import tags
dest=root/'wood-20261219'
commons=[18542990,19572440,38848034]
oi=["7c3b876233adde13","f6b18f69ec5b4f5c","c4f2aabceda78470","c8dd79406a936789","eb6a86761c81fcad","e916dd0b766b2f40","d7d3cd41bacca7b5","a60adec7b6f984e2","4b73b48c7858ae18","ef87eba394783972","1fd97b32298d03ae","9c1cc45179a1aaba"]
ids=commons+oi
def pool():
    _,seen,skip=prior()
    found=sources()[0]
    for batch,h in [('office','21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945'),
                    ('lounge','a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1')]:
        for r in json.loads(pinned(Path('Reports')/(batch+'-20261219')/'binding.json',h))['records']:
            seen.update(tags(r['source']))
            skip.add(r['sha256'])
    return found,seen,skip

from collect_room_couch import source,ids as classes,defaultdict,pins
from sofa_field import aliases,guard,download,Image,BytesIO,save,sha,canonical,requests,time

def identities(t):
    return aliases(['name:'+t['author'],'flickr:'+t['account'].rstrip('/').split('/')[-1],t['page']])|{'id:'+t['id']}

def candidates():
    found,seen,skip=pool()
    classes_all=classes[:4]+['/m/078n6m']
    blocked={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    labels=defaultdict(list)
    for i,r in enumerate(source('boxes')):
        k,_,label,conf=r[:4]
        if label=='/m/01g317':blocked.add(k)
        if label not in classes_all:continue
        if conf!='1' or '1' in r[10:]:blocked.add(k)
        labels[k].append([classes_all.index(label),i,*map(float,r[4:8])])
    for r in source('images'):
        k,subset,_,page,lic,account,name=r[:7]
        if k in blocked or subset!='validation' or r[-1]!='0.0':continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        if not any(b[0] in (2,4) for b in labels.get(k,[])):continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        t=dict(id=k,profile='room',author=name,page=page,license=lic,account=account,boxes=labels[k],
               url=f'https://open-images-dataset.s3.amazonaws.com/validation/{k}.jpg')
        if not identities(t)&seen:yield t

def collect(fetch=False):
    found,seen,skip=pool()
    for i in commons:
        keys=tags(found[i])
        require(not keys&seen,i)
        seen.update(keys)
    rows=collect_batch(dest,commons,(found,seen,skip),False)
    available={t['id']:t for t in candidates()}
    used=0
    for i in oi:
        guard()
        t=available[i]
        require(not identities(t)&seen,i)
        seen.update(identities(t))
        f=dest/(i+'.jpg')
        if not f.exists():
            if not fetch:continue
            time.sleep(1)
            try:raw=download(t['url'],2*1024**2)
            except (ValueError,requests.RequestException) as e:
                print(i,str(e)[:100])
                if getattr(getattr(e,'response',None),'status_code',None)==429:break
                continue
        else:raw=f.read_bytes()
        used+=len(raw)
        require(used<=24*1024**2 and sha(raw) not in skip and 'sha:'+sha(raw) not in seen,i)
        im=Image.open(BytesIO(raw))
        if im.format!='JPEG' or max(im.size)>2048 or im.getexif().get(274,1)!=1:continue
        im.load()
        save(f,raw)
        rows.append(dict(source=t,sha256=sha(raw),size=list(im.size),bytes=len(raw)))
        if fetch:print(i,im.size,len(raw))
    return rows
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
