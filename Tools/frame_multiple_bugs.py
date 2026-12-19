"""Deterministic development-only 640x480 frames. No automatic labels."""
from collect_multiple_bugs import dest,options,download,time,folder
from acquire_bug_confusers import guard,pinned,Image,io,require,json,sha
from review_spiders import save
import cv2,numpy as np

def frames():
    guard()
    cv2.setNumThreads(1)
    rows=json.loads(pinned(dest/'intake.json','b27d43868dbe2fe057594744fb84f9394f2e68a80cc58bb5ddc591b56acc5637'))
    require(len(rows)==len({r['group'] for r in rows})==2,'inventory')
    rows.extend(json.loads(pinned(dest/'aggregation.json','441d2eede8a634467eec7a2063a0cf5411f2f5f405540e2f5d4c228af1a75a24')))
    for row in rows:
        j,i=map(int,row['selection'].split('.'))
        p=dest/f'query-{j}.json'
        obs=json.loads(p.read_bytes())['results'][i]
        ref,=[a for a in options(p,row['taxon']) if a['page'].endswith('/'+str(obs['id']))]
        require(all(row[k]==v for k,v in ref.items()),row['key'])
    first=rows[0]
    obs=json.loads((dest/'query-7.json').read_bytes())['results'][0]
    for photo in obs['photos'][:3]:
        key='inat-photo-'+str(photo['id'])
        url=photo['url'].replace('/square.','/large.')
        require(photo['license_code']=='cc0' and url==first['url'].replace('224690721',str(photo['id'])),key)
        path=dest/(key+'.jpg')
        if not path.exists():
            time.sleep(1)
            with path.open('xb') as f:f.write(download(url,1300000))
        data=path.read_bytes()
        with Image.open(io.BytesIO(data)) as im:size=list(im.size)
        rows.append(dict(first,key=key,url=url,sha256=sha(data),size=size,distance=None,attribution=photo['attribution']))
    webs=json.loads(pinned(dest/'webs.json','f3efa23529fbacbb3e98532288b3b27b636cabc5cce6ebb7d61308e9fa6a1d9e'))
    for row in webs:
        ref,=options(folder/'mates.json',None,[int(row['selection'].split('.')[1])])
        require(all(row[k]==v for k,v in ref.items()),row['key'])
    rows.extend(webs)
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
    for r in frames(): print(r['key'])


