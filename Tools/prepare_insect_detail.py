"""Deterministic development-only 640x480 frames. No automatic labels."""
from bug_source_intake import folder as dest
from acquire_bug_confusers import guard,pinned,Image,io,require,json,sha
from review_spiders import save
import cv2,numpy as np

def frames():
    guard()
    cv2.setNumThreads(1)
    rows=json.loads(pinned(dest/'intake.json','d6e533a560ddd89863971cc4e498d121deb68b3cf31fbb2afb310ea755b2fa1a'))
    rows.extend(json.loads(pinned(dest/'pairs.json','e53e2ab0af20354352bb1c03eb3d32a2a6260030affb06261b3837c17470f53e')))
    rows.extend(json.loads(pinned(dest/'two.json','c9269327ffcf035b6a70ef04a3e0fca72a482f626be25db4ccad64e2f184deb3')))
    require(len(rows)==len({r['group'] for r in rows})==17,'inventory')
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
