"""Verify all development insect image and label pairs against their source records."""
from pathlib import Path as P
from collections import Counter
import json,hashlib,io,zipfile
import cv2,numpy as np
from PIL import Image,ImageOps

def letterbox(im,size):
    scale=min(size[0]/im.width,size[1]/im.height)
    w,h=round(im.width*scale),round(im.height*scale)
    x,y=(size[0]-w)//2,(size[1]-h)//2
    canvas=Image.new('RGB',size,(110,110,110))
    canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
    return canvas,(x,y,w,h)

def project(row,layout):
    x,y,w,h=layout
    labels=[]
    for box in row['boxes']:
        a=box['xyxy_normalized']
        if isinstance(a,str):a=list(map(float,a.split()))
        l,t,r,b=[round(u+v*s) for u,v,s in zip((x,y,x,y),a,(w,h,w,h),strict=True)]
        assert 0<=l<r<=640 and 0<=t<b<=480
        labels.append('%d %.9f %.9f %.9f %.9f\n'%(classes.index(box['class']),(l+r)/1280,(t+b)/960,(r-l)/640,(b-t)/480))
    return ''.join(labels).encode('ascii')

if not __debug__:raise RuntimeError('Assertions required')
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(P(p).read_bytes())
root=P('.codex-tmp/yolo-training')
dest=P('.codex-tmp/bugs-lineage')
dest.mkdir(exist_ok=True)
coverage=P('Reports/six-review-674-20261218/coverage.json')
assert sha(coverage.read_bytes())=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
D={r['key'][5:]:r for r in read(coverage)['rows'] if r['key'].startswith('bugs/')}
names=['inat-context-comparison-split-20261122','inat-training-context-20261123','inat-field-context-20261123-v2','pet-training-negative-candidates-20261122','red-edge-negative-candidates-20261122','house-context-20261123','context-20261217','eval-20261218','field-scale-candidates-20261122']
sources={}
inputs={}
for i,n in enumerate(names):
    path=P('TrainingData/bugs-'+n+'.json')
    inputs[path.as_posix()]=sha(path.read_bytes())
    doc=read(path)
    for j,r in enumerate(doc.get('records',doc.get('rows'))):
        key=r['key'] if 'key' in r else ('red-edge-' if i==4 else 'commons-')+str(r['id'])
        if key not in D:continue
        assert key not in sources
        sources[key]=(i,j,r)
assert len(D)==198 and sources.keys()==D.keys()
classes=['Cockroach','Spider']
results=[]
prepared=root/'bugs-house-context-20261123/prepared.json'
assert sha(prepared.read_bytes())=='60f7f4e9f002607605cdc120944734bad0943ebbe4c9613b5eb062b846a9b0c4'
video=P('D:/MagicMRTraining/bugs-color-sources-20261123/larva-robot.mov.mp4')
clip=next(x for x in read(prepared)['videos'] if x['filename']==video.name)
assert sha(video.read_bytes())==clip['sha256']
frames={}
cap=cv2.VideoCapture(str(video),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
try:
    ids={r['frame_index']:r for r in clip['frames'] if r['key'] in D}
    assert sorted(ids)==[33,121,213,304]
    for index in range(max(ids)+1):
        ok,content=cap.read()
        assert ok
        if index in ids:
            r=ids[index]
            assert sha(content.tobytes())==r['raw_frame_sha256']
            frames[r['key']]=Image.fromarray(cv2.cvtColor(content,cv2.COLOR_BGR2RGB))
finally:cap.release()

def replay(k,i,r,raw,img):
    if i==7:return 'native'
    if i==5:
        if k in frames:
            assert r['original_sha256']==clip['sha256'] and r['frame_index']==int(k[-4:])
            im=frames[k]
        else:
            original=(prepared.parent/'images'/(k+'.jpg')).read_bytes()
            assert sha(original)==r['original_sha256']
            im=Image.open(io.BytesIO(original))
    else:im=Image.open(io.BytesIO(raw))
    if i in (3,4):im=ImageOps.exif_transpose(im)
    im=im.convert('RGB')
    framed,(x,y,w,h)=letterbox(im,(640,480))
    if i==4:
        pad=Image.new('RGB',(640,480),(114,114,114))
        pad.paste(framed.crop((x,y,x+w,y+h)),(x,y))
        framed=pad
    ok,jpg=cv2.imencode('.jpg',np.asarray(framed)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
    if ok and jpg.tobytes()==img:return 'cv90_114' if i==4 else 'cv90_110'
    pic=ImageOps.contain(im,(640,480),Image.Resampling.LANCZOS)
    canvas=Image.new('RGB',(640,480),(25,25,25))
    canvas.paste(pic,((640-pic.width)//2,(480-pic.height)//2))
    buf=io.BytesIO()
    canvas.save(buf,format='JPEG',quality=94,subsampling=0)
    if buf.getvalue()==img:return 'pil94'
    raise ValueError('recipe')

def verify(k,z):
    i,j,r=sources[k]
    row=D[k]
    split=row['role']
    assert split in ('train','valid')
    img=z.read('bugs/'+split+'/images/'+k+'.jpg')
    lab=z.read('bugs/'+split+'/labels/'+k+'.txt')
    assert sha(img)==row['image'] and sha(lab)==row['label']
    raw=P(r.get('source_path',r.get('path'))).read_bytes()
    assert sha(raw)==r.get('source_sha256',r.get('sha256')),('source',k)
    w,h=Image.open(io.BytesIO(img)).size
    if i==0:
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        assert im.size==tuple(r['size']) and r['split']==split
        canvas,layout=letterbox(im,(640,480))
        ok,jpeg=cv2.imencode('.jpg',np.asarray(canvas)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
        assert ok and jpeg.tobytes()==img,('encode',k)
        assert project(r,layout)==lab,('labels',k)
        kind='cv90_projected'
    else:
        expected=[None,'camera_sha256','camera_sha256','training_image_sha256','review_input_sha256',
                  'sha256','camera_sha256','sha256','camera_sha256'][i]
        assert r[expected]==sha(img),('frame',k)
        assert r.get('label_sha256',sha(b''))==sha(lab),('labels',k)
        if i==7:
            gt=list(zip(r['box_classes'],r['boxes_xyxy'],strict=True))
        elif i in (3,4):
            assert r['boxes']==[]
            gt=[]
        else:
            box=r.get('box',r.get('xyxy_camera_px'))
            gt=[] if not box else [(r.get('class_name',r.get('class')),box)]
        decoded=[]
        for line in lab.decode().splitlines():
            c,x,y,b,d=map(float,line.split())
            assert c in [0,1] and b>0 and d>0
            decoded.append((classes[int(c)],[round((x-b/2)*w),round((y-d/2)*h),round((x+b/2)*w),round((y+d/2)*h)]))
        assert decoded==gt,('boxes',k,decoded,gt)
        kind=replay(k,i,r,raw,img)
    assert len(lab.splitlines())==row['boxes']
    return dict(key=k,manifest=names[i],index=j,source=sha(raw),original=r.get("original_sha256",sha(raw)),method=kind,image=row['image'],label=row['label'],split=split)
with zipfile.ZipFile(root/'six-dev-650-r2-20261218.zip') as z:
    for k in sorted(D):
        results.append(verify(k,z))
assert len({r['image'] for r in results})==198
assert Counter(r['split'] for r in results)==dict(train=182,valid=16)
assert len({r['original'] for r in results})==195
print(Counter(r['method'] for r in results))
inputs[prepared.as_posix()]=sha(prepared.read_bytes())
inputs[video.name]=clip['sha256']
(dest/'lineage.json').write_bytes(json.dumps(dict(opencv=cv2.__version__,pillow=Image.__version__,inputs=inputs,coverage=sha(coverage.read_bytes()),records=results),indent=2).encode())

