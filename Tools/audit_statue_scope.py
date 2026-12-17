"""Audit statue development labels and stage one unassigned ceramic negative."""
if not __debug__: raise RuntimeError('Run without -O')
from lock_six_test_20261218 import BASE,PIN,LOCK,sha,perceptual
import zipfile,io,hashlib,json
from pathlib import Path
p=Path('.codex-tmp/yolo-training/six-dev-652-20261218.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
z=zipfile.ZipFile(p)
from PIL import Image,ImageDraw,ImageOps
out=Path('.codex-tmp/statue-r1')
out.mkdir(exist_ok=True)
keys=sorted(k for k in z.namelist() if k.startswith('statue/') and '/images/' in k)
assert __debug__ and len(keys)==126 and z.testzip() is None
assert len(set(z.namelist()))==len(z.namelist())
records=[]
for i,k in enumerate(keys):
 if i%25==0: page=Image.new('RGB',(1000,950),'#20232a')
 raw=z.read(k)
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 target=k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
 label=z.read(target)
 boxes=[]
 w,h=im.size
 thumb=ImageOps.contain(im,(198,172))
 tw,th=thumb.size
 name='empty'
 for row in label.decode().splitlines():
  c,x,y,a,b=map(float,row.split())
  l,t,u,v=x-a/2,y-b/2,x+a/2,y+b/2
  assert c in (0,1) and -1e-6<=l<u<=1.000001 and -1e-6<=t<v<=1.000001
  name=('' if not boxes else name)+['S','B'][int(c)]
  boxes.append([round(l*w),round(t*h),round(u*w),round(v*h)])
  ImageDraw.Draw(thumb).rectangle((l*tw,t*th,u*tw,v*th),outline=['#ff1977','#00ffff'][int(c)],width=1)
 records.append(dict(index=i,image=k,imageSHA256=hashlib.sha256(raw).hexdigest(),labelSHA256=hashlib.sha256(label).hexdigest(),size=[w,h],boxes=boxes,name=name,small=any(min(u-l,v-t)*640/max(w,h)<48 for l,t,u,v in boxes)))
 X=i%5*200;Y=i%25//5*190
 page.paste(thumb,(X+(200-tw)//2,Y+17))
 ImageDraw.Draw(page).text((X+4,Y+1),f'{i} {name} {Path(k).stem[:18]}',fill='white')
 if i%25==24 or i==125:page.save(out/f'{i//25}.jpg',quality=95)
from collections import Counter
print(Counter((r['image'].split('/')[1],r['name']) for r in records))
print('edge',[r['index'] for r in records if any(min(l,t,r['size'][0]-u,r['size'][1]-v)<=2 for l,t,u,v in r['boxes'])])
print('small',[r['index'] for r in records if r['small']])

def read(path,h):
 data=Path(path).read_bytes()
 assert sha(data)==h,path
 return json.loads(data)
assert len({r['imageSHA256'] for r in records})==126
assert sum(len(r['boxes']) for r in records)==137
assert len([r for r in records if not r['boxes']])==23
assert sum(len(r['boxes'])>1 for r in records)==30
assert json.loads(z.read('statue/data.yaml').split(b'names: ')[1])==['Statue','BronzeBeast']
assert {k for k in z.namelist() if k.startswith('statue/') and '/labels/' in k}=={k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt' for k in keys}
lookup={Path(r['image']).stem:r for r in records}
for r in records:
 w,h=r['size']
 assert all(0<=l<u<=w and 0<=t<v<=h for l,t,u,v in r['boxes'])
 r['edge']=any(min(l,t,w-u,h-v)<=2 for l,t,u,v in r['boxes'])
pins={'pack':'a3088003abf0a2565cd0ed48a1bdd7f17b50c4fc5e674f7b5684942ffaee459f',
      'pose':'076768c9f127c49aa2cfbb973ac395bdbbc27c69d6468bfb15c8c5c465b2987c',
      'rider':'8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0'}
for batch,digest in pins.items():
 doc=read('TrainingData/statue-'+batch+'-20261218.json',digest)
 assert doc['training_approved'] is False
 for m in doc['records']:
  r=lookup[batch+'-'+str(m['id'])]
  assert r['imageSHA256']==m['sha256'] and r['size']==m['size'] and '/train/' in r['image']
  assert m['boxes']==[[{'S':'Statue','B':'BronzeBeast'}[c],*xy] for c,xy in zip(r['name'],r['boxes'])]
  assert m['status']=='HOLD_NOT_NEGATIVE'
  r.update(sourceStatus=m['status'],batchStatus=doc['status'])
assert sum('sourceStatus' in r for r in records)==27
prior=read('TrainingData/statue-profile-split-v4.json','2ff3bee8f183db168cd5477f2f43282893a56c8f125fd9997a2f1e5ae548f6da')
for m in prior['records']:
 r=lookup.get(m['image_id'])
 if r and not r['boxes']:
  assert m['sha256']==r['imageSHA256'] and not m['boxes']
  meta=m['provenance']
  r['material']=meta.get('medium',meta.get('material'))
print('material',sum(bool(r.get('material')) for r in records))
q='3cedd9efbc519d839c588ae708c9524abf160c68a108a19a7e5448d7393ffab7'
pages=read(p.parent/'pack-20261218/qs2.json',q)['query']['pages']
item,=[m for m in (pages.values() if isinstance(pages,dict) else pages) if m['pageid']==65904514]
info=item['imageinfo'][0]
meta=info['extmetadata']
assert 'ceramic' in meta['ImageDescription']['value'] and 'Crown Lynn Potteries Ltd' in meta['Artist']['value']
path=p.parent/'pack-20261218/65904514.jpg'
raw=path.read_bytes()
assert sha(raw)=='e7d31c5012ca9287cda2be498fb2ea150c35bd680c3e1b41e01388d856e50385'
im=Image.open(io.BytesIO(raw))
assert im.size==(info['thumbwidth'],info['thumbheight'])==(500,375)
def sig(image):return [perceptual(image),perceptual(ImageOps.mirror(image))]
s=sig(im)
def distance(b):
 assert sha(b)!=sha(raw)
 with Image.open(io.BytesIO(b)) as image:t=sig(image)
 return min((a^b).bit_count() for a in s for b in t)
tokens=[b'65904514',b'crown lynn',b'aucklandmuseum',sha(raw).encode()]
def screen(b):
 low=b.lower()
 assert not any(t in low for t in tokens)
for f in Path('TrainingData').rglob('*.json'):screen(f.read_bytes())
locked=read(LOCK,'69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
with BASE.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==PIN
with zipfile.ZipFile(BASE) as test:
 screen(test.read('index.json'))
 ds=[distance(test.read(r['image'])) for r in locked['records']]
dev=[distance(z.read(k)) for k in z.namelist() if '/images/' in k]
print(len(dev),len(ds),min(dev),min(ds))
assert len(ds)==90 and len(dev)==652 and min(dev+ds)>7
proposal=dict(key='statue/ceramic-65904514',image=sha(raw),size=list(im.size),label=sha(b''),gt=[],
 source='Crown Lynn Potteries Ltd / Auckland Museum',page=info['descriptionurl'],license=meta['LicenseUrl']['value'],
 description=meta['ImageDescription']['value'],metadata=q,split='candidate',training_approved=False)
report=Path('Reports/statue-scope-20261218')
report.mkdir(exist_ok=True)
result=dict(archive=sha(p.read_bytes()),active=PIN,pins=pins,development_min=min(dev),locked_min=min(ds),records=records,proposal=proposal)
for target,data in [(report/'audit.json',json.dumps(result,indent=2).encode()+b'\n'),(out/'ceramic-65904514.txt',b'')]:
 if not target.exists():
  with target.open('xb') as f:f.write(data)
 assert target.read_bytes()==data
 print(sha(data))

