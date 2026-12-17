from pathlib import Path
import json,hashlib,zipfile,io
from collections import Counter
from PIL import Image,ImageOps,ImageDraw
root=Path('.codex-tmp/yolo-training')
out=Path('.codex-tmp/room-r1')
out.mkdir(exist_ok=True)
p=root/'six-dev-652-20261218.zip'
z=zipfile.ZipFile(p)
keys=sorted(k for k in z.namelist() if k.startswith('room/') and '/images/' in k)
names=json.loads(z.read('room/data.yaml').split(b'names: ')[1])
if not __debug__: raise ValueError('Run without -O')
def sha(b):return hashlib.sha256(b).hexdigest()
archive=sha(p.read_bytes())
assert archive=='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
assert names==['chair','couch','bed','dining table']
pins={
 "TrainingData/pet-room-occlusion-20261218.json": "5cfd7ca63d8fe21f08e3685631b86643093832ceab1e3ee374cfe3a3c3975978",
 "TrainingData/room-context-20261217.json": "73578000160ba5f3af7b00f43825844eeb4acb21cba13315b5ae7456e6e33cf6",
 "TrainingData/room-eval-20261218.json": "aab6aa2fe0c87a7eeb4bba5707d569a801510a7c90c81908e40d4cad10dd103a",
 "TrainingData/room-furniture-coco-development-split-20261122.json": "acc1d8a5f6fa9bc2c48e139d6b31e4dae2941ca2f177a39131526c60cc449c97",
 "TrainingData/room-home-20261218.json": "c58fb5ad72aa7218501dba680ae1acfdfa42ee5afe89eedb4b8c5a90fef0f2d0",
 "TrainingData/room-more-20261217.json": "7e4d56791f76e729086260d43d89bcd14f956de0db8c0994c9eeaf1cfc6f17da",
 "TrainingData/room-places-20261217.json": "8a5000dd7eb67ed2dccb53602feea5146afbafa7b68722eef1afb7a4c072e7ae"
}
src={}
for f,h in pins.items():
 raw=Path(f).read_bytes()
 assert sha(raw)==h
 for m in json.loads(raw)['records']:
  if m.get('profile','room')!='room' or m.get('split')=='test':continue
  if 'development-split' in f and m['split']!='train':continue
  key=m.get('image_id') or 'occlusion-'+str(m['id'])
  assert key not in src
  src[key]=m,f
assert len(keys)==len(src)==93
assert len(z.namelist())==len(set(z.namelist()))
def label(k):return k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
assert set(map(label,keys))=={k for k in z.namelist() if k.startswith('room/') and '/labels/' in k}
records=[]
for i,k in enumerate(keys):
 key=Path(k).stem
 m,f=src.pop(key)
 raw=z.read(k)
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 w,h=im.size
 assert sha(raw)==m['sha256'] and [w,h]==m.get('size',[w,h]) and k.split('/')[1]==m.get('split','train'),key
 if 'development-split' in f:
  expected=[[a['class'],*[round(v*l) for v,l in zip(a['xyxy_normalized'],[w,h,w,h])]] for a in m['boxes']]
 elif 'occlusion' in f:expected=m['boxes']
 else:expected=[[c,*b] for c,b in zip(m['box_classes'],m['boxes_xyxy'],strict=True)]
 lab=z.read(label(k))
 boxes=[]
 for line in lab.decode().splitlines():
  c,x,y,a,b=map(float,line.split())
  l,t,u,v=x-a/2,y-b/2,x+a/2,y+b/2
  assert c in range(4) and -1e-6<=l<u<=1.000001 and -1e-6<=t<v<=1.000001
  boxes.append([names[int(c)],round(l*w),round(t*h),round(u*w),round(v*h)])
 assert boxes==expected,(key,boxes,expected)
 assert len(boxes)==len(set(map(tuple,boxes)))
 if i%16==0:page=Image.new('RGB',(1120,920),'#191c24')
 thumb=ImageOps.contain(im,(278,209))
 tw,th=thumb.size
 draw=ImageDraw.Draw(thumb)
 pairs=[]
 for j,(cls,l,t,u,v) in enumerate(boxes):
  assert 0<=l<u<=w and 0<=t<v<=h
  color=['#00ffff','#ff53cf','#adff21','#ffb125'][names.index(cls)]
  draw.rectangle((l*tw/w,t*th/h,u*tw/w,v*th/h),outline=color)
  for a,(other,L,T,U,V) in enumerate(boxes[:j]):
   area=max(0,min(u,U)-max(l,L))*max(0,min(v,V)-max(t,T))
   if area:
    A=(u-l)*(v-t);B=(U-L)*(V-T)
    pairs.append(dict(indices=[a,j],same=other==cls,iou=round(area/(A+B-area),4),fraction=round(area/min(A,B),4)))
 X=i%4*280;Y=i%16//4*230
 page.paste(thumb,(X+(280-tw)//2,Y+17))
 ImageDraw.Draw(page).text((X,Y),f"{i} {key} "+''.join('CSBT'[names.index(b[0])] for b in boxes),fill='white')
 if i%16==15 or i==len(keys)-1:page.save(out/f'{i//16}.jpg',quality=94)
 records.append(dict(index=i,key=key,image=sha(raw),label=sha(lab),source=f,split=k.split('/')[1],size=[w,h],boxes=boxes,pairs=pairs))
overlap=[r['index'] for r in records if any(a['same'] and a['fraction']>=.3 for a in r['pairs'])]
assert overlap==[1,4,5,44,45,48,66,79,81,87]
changes={}
def chair(l,t,u,v):
 return f"0 {(l+u)/1000:.9f} {(t+v)/750:.9f} {(u-l)/500:.9f} {(v-t)/375:.9f}"
for i in (1,45):
 r=records[i]
 path=label(keys[i])
 lines=z.read(path).decode().splitlines()
 if i==1:
  assert r['key']=='2b2c4fe6d63a13e4' and r['boxes'][5]==['chair',797,250,1024,507]
  lines.pop(5)
 else:
  assert r['key']=='commons-28289869' and r['boxes'][1]==['chair',18,199,169,375]
  lines[1:2]=[chair(18,198,70,375),chair(26,244,170,375)]
 data=('\n'.join(lines)+'\n').encode()
 changes[path]=data
 (out/(r['key']+'.txt')).write_bytes(data)
 gt=[]
 w,h=r['size']
 im=Image.open(io.BytesIO(z.read(keys[i]))).convert('RGB')
 draw=ImageDraw.Draw(im)
 for j,line in enumerate(lines):
  c,x,y,a,b=map(float,line.split())
  xy=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
  l,t,u,v=xy
  assert 0<=l<u<=w and 0<=t<v<=h
  gt.append([names[int(c)],xy])
  draw.rectangle(xy,outline=['cyan','orange','lime','magenta'][j%4],width=2)
  draw.text((l+3,t+3),str(j+1),fill='white',stroke_width=2,stroke_fill='black')
 im.thumbnail((800,560))
 im.save(out/f'after{i}.jpg',quality=97)
 r['proposal']=dict(path=path,sha256=sha(data),gt=gt,yolo=lines)
def scan(patch):
 hits=[]
 labels=[k for k in z.namelist() if '/labels/' in k and k.endswith('.txt')]
 assert len(labels)==652
 for k in labels:
  boxes=[]
  for line in patch.get(k,z.read(k)).decode().splitlines():
   c,x,y,w,h=map(float,line.split())
   for j,(C,X,Y,W,H) in enumerate(boxes):
    if c!=C:continue
    a=max(0,min(x+w/2,X+W/2)-max(x-w/2,X-W/2))
    b=max(0,min(y+h/2,Y+H/2)-max(y-h/2,Y-H/2))
    iou=a*b/(w*h+W*H-a*b)
    if iou>=.9:hits.append([k,j,len(boxes),round(iou,5)])
   boxes.append((c,x,y,w,h))
 return hits
before=scan({})
after=scan(changes)
print(before,after)
z.close()
report=dict(archive=archive,inputs=pins,training_approved=False,overlap=overlap,records=records,
            same_class_iou_ge_090_before=before,same_class_iou_ge_090_after=after)
dest=Path('Reports/room-scope-20261218/audit.json')
dest.parent.mkdir(exist_ok=True)
body=json.dumps(report,sort_keys=True,indent=2).encode()+b'\n'
if not dest.exists():dest.write_bytes(body)
assert dest.read_bytes()==body
print(sha(body))
