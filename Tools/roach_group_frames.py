"""Rebuild frames offline by default. --fetch requires bounded public CC photo inputs."""
from roach_group_sources import (inputs,guard,sys,time,dest,get,json,entry,screen,root,
    require,tokens,sha,fingerprints,signature,Image,io,save)
from acquire_bug_confusers import pinned
import cv2,numpy as np

selection=[(6,0,0),(6,0,5),(6,54,0),(6,54,5),(6,2,0),(6,115,0),
           (13,22,0),(13,26,0),(12,0,0),(14,3,0),(15,7,0),(3,1,0)]

def wall(seen,known,fetch,start):
    from source_boundary794 import aliases,identities
    metadata=pinned(root/'bugs-eval-20261218/meta-90.json','f9221e707e926f93acaf9333cebf7fc5f425aefa4005d01f2797eb440d3cf314')
    item,=[p for p in json.loads(metadata)['query']['pages'] if p['pageid']==40070042]
    info=item['imageinfo'][0]
    m=info['extmetadata']
    author='NY State IPM Program at Cornell University'
    group='https://www.flickr.com/people/99758165@N06'
    page=info['descriptionurl']
    require(group in m['Artist']['value'] and author in ' '.join(m['Artist']['value'].split()),'author')
    license_url=m['LicenseUrl']['value']
    require(license_url=='https://creativecommons.org/licenses/by/2.0','license')
    ids=identities(aliases([author,author+' from New York, USA',group,page])|{'id:wiki-40070042','id:commons-40070042'})
    require(not fingerprints(ids)&seen,'prior group')
    path=dest/'commons-40070042.jpg'
    url=info['url'].split('?')[0]
    if fetch and not path.exists():get(path,url,520000,start)
    raw=pinned(path,'301d78e6a116c891388fb000f405b9e6676cf47d827d13232a459a6f7bd895ba')
    require(len(raw)==info['size'] and not fingerprints({'sha:'+sha(raw)})&seen,'source')
    sig=signature(raw)
    distance=min((a^b).bit_count() for old in known for a in old for b in sig)
    require(distance>7,'similar')
    return dict(key='commons-40070042',page=page,author=author,group=group,license='cc-by',
        license_url=license_url,attribution=author+' / CC BY 2.0 / lower crop and resize',
        taxon='Periplaneta americana',query=sha(metadata),url=url,size=[931,1200],sha256=sha(raw),
        crop=[0,568,931,1200],distance=distance)

def collect(fetch=False):
    start=time.monotonic()
    seen,ids,known=inputs()
    rows=[]
    active=[tuple(map(int,s.split('.'))) for s in sys.argv[2:]] if fetch and len(sys.argv)>2 else selection
    require(0<len(active)<=14,'selection')
    groups={}
    for j,i,n in active:
        b=(dest/f'q{j}.json').read_bytes()
        r=entry(j,i,n,b)
        if not r or not screen(r,seen,ids):continue
        require(groups.setdefault(r['group'],r['page'])==r['page'],'single observation per group')
        r['url']=r['url'].replace('/large.','/medium.')
        path=dest/(r['key']+'.jpg')
        if not fetch and not path.exists():continue
        raw=get(path,r['url'],1500000,start)
        if not raw or fingerprints({'sha:'+sha(raw)})&seen:continue
        with Image.open(io.BytesIO(raw)) as im:
            if im.format!='JPEG' or max(im.size)>1600 or im.getexif().get(274,1)!=1:continue
            size=list(im.size)
        sig=signature(raw)
        distance=min((a^b).bit_count() for old in known for a in old for b in sig)
        if distance<=7:continue
        known.append(sig)
        # Different views of the same observation remain linked by group.
        rows.append(dict(r,distance=distance,size=size,sha256=sha(raw)))
        print(r['key'],j,i,r['taxon'],flush=True)
    rows.append(wall(seen,known,fetch,start))
    return rows

def frames(fetch=False):
    guard()
    cv2.setNumThreads(1)
    rows=collect(fetch)
    for i,r in enumerate(rows):
        key=r['key']
        b=pinned(dest/(key+'.jpg'),r['sha256'])
        with Image.open(io.BytesIO(b)) as im:
            require(list(im.size)==r['size'] and im.getexif().get(274,1)==1,key)
            if 'crop' in r:
                im=im.crop(r['crop'])
            s=min(640/im.width,480/im.height)
            w,h=round(im.width*s),round(im.height*s)
            x,y=(640-w)//2,(480-h)//2
            canvas=Image.new('RGB',(640,480),(110,110,110))
            canvas.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        ok,jpeg=cv2.imencode('.jpg',np.asarray(canvas)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
        require(ok,key)
        payload=jpeg.tobytes()
        save(dest/'frames'/(key+'.jpg'),payload)
        yield dict(r,index=i,frame=sha(payload),content=[x,y,x+w,y+h])

if __name__=='__main__':
    list(frames(sys.argv[1:2]==["--fetch"]))






