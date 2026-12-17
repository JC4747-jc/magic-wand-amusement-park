"""Inspect the pinned bugs development pack and stage a separate two-instance proposal."""
if not __debug__: raise RuntimeError('Run without -O')
import zipfile,io,hashlib,json
from pathlib import Path
p=Path('.codex-tmp/yolo-training/six-dev-652-20261218.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
z=zipfile.ZipFile(p)
from PIL import Image,ImageDraw,ImageOps
out=Path('.codex-tmp/bugs-r1')
out.mkdir(exist_ok=True)
keys=sorted(k for k in z.namelist() if k.startswith('bugs/') and '/images/' in k)
assert len(keys)==198 and z.testzip() is None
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
  name=['roach','spider'][int(c)]
  boxes.append([round(l*w),round(t*h),round(u*w),round(v*h)])
  ImageDraw.Draw(thumb).rectangle((l*tw,t*th,u*tw,v*th),outline=['#ff1977','#00ffff'][int(c)],width=1)
 assert len(boxes)<=1 and all(l<u and t<v for l,t,u,v in boxes)
 records.append(dict(index=i,image=k,imageSHA256=hashlib.sha256(raw).hexdigest(),labelSHA256=hashlib.sha256(label).hexdigest(),size=[w,h],boxes=boxes,name=name,small=any(min(u-l,v-t)*640/max(w,h)<48 for l,t,u,v in boxes)))
 X=i%5*200;Y=i%25//5*190
 page.paste(thumb,(X+(200-tw)//2,Y+17))
 ImageDraw.Draw(page).text((X+4,Y+1),f'{i} {name}',fill='white')
 if i%25==24 or i==197:page.save(out/f'{i//25}.jpg',quality=95)
from collections import Counter
print(Counter((r['image'].split('/')[1],r['name']) for r in records))
print('small',[r['index'] for r in records if r['small']])

def sha(data): return hashlib.sha256(data).hexdigest()
def write_once(path,data):
 if not path.exists():
  with path.open('xb') as f: f.write(data)
 assert path.read_bytes()==data
assert len(set(r['imageSHA256'] for r in records))==198
assert {k for k in z.namelist() if k.startswith('bugs/') and '/labels/' in k}=={k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt' for k in keys}
assert b'["Cockroach", "Spider"]' in z.read('bugs/data.yaml')
assert sum(r['small'] for r in records)==10
sources={'bugs-inat-field-context-20261123-v2':'47e2c63c98c3d3383d6cc3700ebc95ece55d9f9f34f0c0f5d879f97a5f93d858',
         'bugs-inat-training-context-20261123':'50e40d59ac3a38786f46c8e2ebb017d5ec3b54d042288e4e5faddb3301f4c2b8'}
rows={}
for key,digest in sources.items():
 data=Path('TrainingData',key+'.json').read_bytes()
 assert sha(data)==digest
 for row in json.loads(data)['rows']:
  assert row['key'] not in rows
  rows[row['key']]=row
for rec in records:
 row=rows.get(Path(rec['image']).stem)
 if row:
  assert row['camera_sha256']==rec['imageSHA256'] and row['label_sha256']==rec['labelSHA256']
  assert row['class_name']=={'empty':'Other','roach':'Cockroach','spider':'Spider'}[rec['name']]
  rec['verifiedSource']=row['taxon']
print('matched',sum('verifiedSource' in r for r in records))
proposal=rows['inat-photo-747009561']
assert proposal['decision']=='hold' and proposal['license_code']=='cc0'
for row in rows.values():
 if row['decision']=='hold':
  assert sha(Path(row['source_path']).read_bytes())==row['sha256']
  assert sha(Path(row['camera_path']).read_bytes())==row['camera_sha256']
assert proposal['camera_sha256'] not in {r['imageSHA256'] for r in records}
assert sum(row['source_group']==proposal['source_group'] for row in rows.values())==1
im=Image.open(proposal['camera_path']).convert('RGB')
assert im.size==(640,480)
boxes=[[249,143,475,228],[313,208,452,350]]
report=Path('Reports/bugs-scope-20261218')
report.mkdir(parents=True,exist_ok=True)
label=report/(proposal['key']+'.proposed.txt')
write_once(label,''.join(f'1 {(l+u)/1280:.9f} {(t+v)/960:.9f} {(u-l)/640:.9f} {(v-t)/480:.9f}\n' for l,t,u,v in boxes).encode())
decoded=[]
for line in label.read_text().splitlines():
 c,x,y,a,b=map(float,line.split())
 assert c==1
 decoded.append([round((x-a/2)*640),round((y-b/2)*480),round((x+a/2)*640),round((y+b/2)*480)])
assert decoded==boxes
for box,color in zip(decoded,['#00ffff','#ff1977']):
 ImageDraw.Draw(im).rectangle(box,outline=color,width=2)
im.save(out/'pair.png')
result=dict(status='UNASSIGNED_PROPOSAL_PENDING_INDEPENDENT_REVIEW',archive=sha(p.read_bytes()),sources=sources,
 candidate={k:proposal[k] for k in ['key','author','photo_page','source_group','license_code','sha256','camera_sha256']},
 boxes=decoded,labelSHA256=sha(label.read_bytes()),rows=records)
write_once(report/'audit.json',json.dumps(result,indent=2).encode()+b'\n')

