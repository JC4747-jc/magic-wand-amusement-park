"""Verify pet box and monocular landmark correspondence on development inputs."""
if not __debug__: raise RuntimeError('Run without -O')
import zipfile,io,hashlib,json
from pathlib import Path
p=Path('.codex-tmp/yolo-training/six-dev-652-20261218.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
z=zipfile.ZipFile(p)
from PIL import Image,ImageDraw,ImageOps
out=Path('.codex-tmp/pet-r1')
out.mkdir(exist_ok=True)
keys=sorted(k for k in z.namelist() if k.startswith('pet/') and '/images/' in k)

from collections import Counter
def sha(b):return hashlib.sha256(b).hexdigest()
pins={'Reports/pet-v2-background-20261121/frozen-v2.json':'2b9c4b29cfc2edaf4a983339a5c73085c82c8bc9ebf4d354fbf0405338041dee',
'TrainingData/pet-context-20261217.json':'2e9f2d8c1cf583f503165b4c5a61b1e26ba3a227e08a6004b17a548c3bfd6839',
'TrainingData/pet-holdout-20261217.json':'8c51505929d06e7184afa59c899ecc5af81c0106a7e5bc8fc612e479ab628822',
'TrainingData/pet-mixed-20261217.json':'f486d05aa47ddc3cfb534847da95fb02ea20b3a577840d830a79680fa7772a9f',
'TrainingData/pet-room-occlusion-20261218.json':'5cfd7ca63d8fe21f08e3685631b86643093832ceab1e3ee374cfe3a3c3975978'}
src={}
for f,h in pins.items():
 b=Path(f).read_bytes()
 assert sha(b)==h,f
 for m in json.loads(b)['records']:
  if m.get('split')=='test' or m.get('profile','pet')!='pet':continue
  w,height=m['size']
  if f.startswith('Reports'):
   if m['split']!='train':continue
   boxes=[[a['class'],*[round(v*l) for v,l in zip(a['xyxy_normalized'],[w,height,w,height])]] for a in m['boxes']]
   key=m['image_id']
  elif 'occlusion' in f:
   key='occlusion-'+str(m['id'])
   boxes=m['boxes']
  else:
   key=m['image_id']
   boxes=[[cls,*box] for cls,box in zip(m['box_classes'],m['boxes_xyxy'],strict=True)]
  assert key not in src
  src[key]=(m,boxes,f)
assert len(src)==len(keys)==120 and len(z.namelist())==len(set(z.namelist()))
assert json.loads(z.read('pet/data.yaml').split(b'names: ')[1])==['Cat','Dog']
assert {k for k in z.namelist() if k.startswith('pet/') and '/labels/' in k}=={k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt' for k in keys}
proposals={"5":[[624,335],[555,296],[687,298]],"9":[[449,506],[308,405],[508,398]],"14":[[562,331],[523,263],[613,273]],"27":[[427,302],[354,258],[490,246]],"29":[[640,274],[604,192],[710,220]],"37":[[609,341],[554,247],[682,258]],"39":[[536,386],[480,361],[560,345]],"96":[[466,305],[442,285],[472,289]]}
records=[]
for i,k in enumerate(keys):
 key=Path(k).stem
 m,expected,f=src.pop(key)
 raw=z.read(k)
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 w,h=im.size
 assert sha(raw)==m['sha256'] and [w,h]==m['size'] and k.split('/')[1]==m.get('split','train'),key
 label=z.read(k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
 assert sha(label)==m.get('label_sha256',sha(label))
 boxes=[]
 for line in label.decode().splitlines():
  c,x,y,a,b=map(float,line.split())
  l,t,u,v=x-a/2,y-b/2,x+a/2,y+b/2
  assert c in (0,1) and -1e-6<=l<u<=1.000001 and -1e-6<=t<v<=1.000001
  boxes.append([['Cat','Dog'][int(c)],round(l*w),round(t*h),round(u*w),round(v*h)])
 assert boxes==expected,(key,boxes,expected)
 points=m.get('face_points',[None]*len(boxes))
 assert len(points)==len(boxes)
 proposed=str(i) in proposals
 if proposed:
  assert points==[None] and k.split('/')[1]=='train'
  points=[proposals.pop(str(i))]
 if i%20==0:page=Image.new('RGB',(1080,1000),'#191c24')
 thumb=ImageOps.contain(im,(268,180))
 tw,th=thumb.size
 draw=ImageDraw.Draw(thumb)
 for j,((cls,l,t,u,v),pts) in enumerate(zip(boxes,points)):
  assert 0<=l<u<=w and 0<=t<v<=h
  draw.rectangle((l*tw/w,t*th/h,u*tw/w,v*th/h),outline='#ff4091' if cls=='Cat' else '#00edff')
  if pts is not None:
   assert len(pts)==len(set(map(tuple,pts)))==3 and pts[1][0]<pts[2][0] and all(l<=x<u and t<=y<v for x,y in pts)
   for (x,y),color in zip(pts,['yellow','lime','orange']):
    draw.ellipse((x*tw/w-2,y*th/h-2,x*tw/w+2,y*th/h+2),fill=color,outline='black')
 X=i%4*270;Y=i%20//4*200
 page.paste(thumb,(X+(270-tw)//2,Y+17))
 ImageDraw.Draw(page).text((X,Y),f"{i} {key[:20]} "+''.join(b[0][0] for b in boxes),fill='white')
 if i%20==19:page.save(out/f'{i//20}.jpg',quality=94)
 records.append(dict(index=i,proposed=proposed,key=key,image=sha(raw),label=sha(label),source=f,split=k.split('/')[1],size=[w,h],boxes=boxes,points=points))
print(Counter((r['split'],''.join(b[0][0] for b in r['boxes'])) for r in records))
print([(r['index'],j) for r in records for j,pts in enumerate(r['points']) if pts])

ids=[(r['index'],j) for r in records for j,pts in enumerate(r['points']) if pts]
assert not src and not proposals and len(ids)==37 and sum(r['proposed'] for r in records)==8
S=156
page=Image.new('RGB',(6*S,((len(ids)+5)//6)*(S+18)),'#191c24')
for n,(i,j) in enumerate(ids):
 r=records[i];pts=r['points'][j]
 im=Image.open(io.BytesIO(z.read(keys[i]))).convert('RGB')
 x,y=pts[0];d=max(15,max(abs(v-x)+abs(t-y) for v,t in pts)*1.65)
 im=im.crop((round(x-d),round(y-d),round(x+d),round(y+d))).resize((S,S))
 for (a,b),color in zip(pts,['yellow','lime','orange']):
  u=(a-round(x-d))*S/(round(x+d)-round(x-d));v=(b-round(y-d))*S/(round(y+d)-round(y-d))
  ImageDraw.Draw(im).ellipse((u-4,v-4,u+4,v+4),outline=color,width=2)
 X=n%6*S;Y=n//6*(S+18)
 page.paste(im,(X,Y+18))
 ImageDraw.Draw(page).text((X,Y),f'{i}/{j}')
page.save(out/'points.png')
z.close()
counts={split:dict(Counter(b[0] for r in records if r['split']==split for b in r['boxes'])) for split in ('train','valid')}
print(counts, sum(any(r['points']) for r in records))
audit=dict(inputs=pins,archive=sha(p.read_bytes()),training_approved=False,
           order=['nose','screen_left_eye','screen_right_eye'],counts=counts,records=records)
dest=Path('Reports/pet-scope-20261218/audit.json')
dest.parent.mkdir(exist_ok=True)
body=json.dumps(audit,ensure_ascii=False,sort_keys=True,indent=2).encode()+b'\n'
if not dest.exists():dest.write_bytes(body)
assert dest.read_bytes()==body
print(sha(body),sha((out/'points.png').read_bytes()))
