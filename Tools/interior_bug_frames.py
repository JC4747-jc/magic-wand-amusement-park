"""Rebuild frames offline by default. --fetch requires bounded public CC photo inputs."""
from interior_bug_sources import (inputs,guard,sys,time,dest,get,json,entry,screen,
    require,tokens,sha,fingerprints,signature,Image,io,save)
from acquire_bug_confusers import pinned
import cv2,numpy as np

selection=[(2,7,0),(2,1,0),(5,0,0),(5,3,0),(6,8,0),(6,10,0),
           (0,0,0),(0,6,0),(2,2,0),(0,2,0),(2,10,0)]

def collect(fetch=False):
    start=time.monotonic()
    seen,ids,known=inputs()
    rows=[]
    for j,i,n in selection:
        b=(dest/f'q{j}.json').read_bytes()
        r=entry(j,i,n,b)
        if not r or not screen(r,seen,ids):continue
        if r['key'] in {'inat-photo-611208933','inat-photo-465309918','inat-photo-61812931'}:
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
        seen.update(tokens(r))
        rows.append(dict(r,distance=distance,size=size,sha256=sha(raw)))
        print(r['key'],j,i,r['taxon'],flush=True)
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
    list(frames(sys.argv[1:]==["--fetch"]))




