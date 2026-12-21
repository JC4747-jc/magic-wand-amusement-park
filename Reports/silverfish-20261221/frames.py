"""Deterministic development-only 640x480 frames. No automatic labels."""
import sys
sys.path.insert(0,"Tools")
from bug_source_intake import root
dest=root/"silverfish-20261221"
from acquire_bug_confusers import guard,pinned,Image,io,require,json,sha
from review_spiders import save
import cv2,numpy as np

def frames(long=False):
    guard()
    cv2.setNumThreads(1)
    rows=json.loads(pinned(dest/'intake.json','e5768bf620649f645b7018c293375e7501cf1fd073e400148f371faf34b90eb1'))
    if long:
        rows=json.loads(pinned(dest/'long.json','021e9de7182c60e8bcb7489da6e53d9b75713cd96092cce6c8930d1cb4d65960'))
    require(len(rows)==len({r['group'] for r in rows})==(3 if long else 6),'inventory')
    for i,r in enumerate(rows):
        key=r['key']
        b=pinned(dest/(key+'.jpg'),r['sha256'])
        with Image.open(io.BytesIO(b)) as im:
            require(im.getexif().get(274,1)==1,key)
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
