"""Rebuild a conservative Tree development subset, preserving the full source."""
import zipfile,io,hashlib,json
from pathlib import Path
p=Path('.codex-tmp/yolo-training/six-dev-652-20261218.zip')
def sha(b): return hashlib.sha256(b).hexdigest()
if not __debug__: raise RuntimeError('Run without -O')
archive=sha(p.read_bytes())
assert archive=='3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31'
z=zipfile.ZipFile(p)
from PIL import Image,ImageDraw,ImageOps
out=Path('.codex-tmp/tree-r1')
out.mkdir(exist_ok=True)
from collections import Counter
hold={'f135a27fc2b4ae83':'fisheye edge clips right conifer','geo-3091048':'rear trunk under overlapping crown'}
originals={5,13,27,32,39,43,44,45,48,49}
files={'tree/data.yaml':z.read('tree/data.yaml')}
counts=Counter()
keys=sorted(k for k in z.namelist() if k.startswith('tree/') and '/images/' in k)
assert len(keys)==57 and z.testzip() is None
records=[]
for i,k in enumerate(keys):
 if i%9==0: page=Image.new('RGB',(960,840),'#20232a')
 raw=z.read(k)
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 target=(k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
 label=z.read(target)
 stem=Path(k).stem
 split=k.split('/')[1]
 assert split in ('train','valid')
 if stem in hold:
  assert split=='train'
 else:
  files[k]=raw
  files[target]=label
 boxes=[]
 w,h=im.size
 for row in label.decode().splitlines():
  c,x,y,a,b=map(float,row.split())
  r=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
  assert c==0 and 0<=r[0]<r[2]<=w and 0<=r[1]<r[3]<=h
  boxes.append(r)
 records.append(dict(index=i,image=k,imageSHA256=hashlib.sha256(raw).hexdigest(),labelSHA256=hashlib.sha256(label).hexdigest(),size=[w,h],boxes=boxes))
 records[-1].update(hold=hold.get(stem),rawInspected=i in originals,
                    smallAt640=[j for j,(a,b,c,d) in enumerate(boxes) if min(c-a,d-b)*640/max(w,h)<48])
 if stem not in hold:
  counts[split]+=1
  counts[split+'_boxes']+=len(boxes)
  counts[split+'_empty']+=int(not boxes)
 thumb=ImageOps.contain(im,(318,256))
 tw,th=thumb.size
 for x,y,u,v in boxes:
  ImageDraw.Draw(thumb).rectangle((x*tw/w,y*th/h,u*tw/w,v*th/h),outline='#ff1977',width=2)
 X=i%3*320;Y=i%9//3*280
 page.paste(thumb,(X+(320-tw)//2,Y+21))
 ImageDraw.Draw(page).text((X+4,Y+2),f'{i} {Path(k).stem}  [{len(boxes)}]',fill='white')
 if i%9==8 or i==56:page.save(out/f'{i//9}.jpg',quality=94)

assert len(files)==111 and counts['train']==47 and counts['valid']==8
assert sum(len(r['boxes']) for r in records)==46 and counts['valid_boxes']==7
assert [r['index'] for r in records if r['hold']]==[39,43]
assert [r['index'] for r in records if r['smallAt640']]==[13,44,45]
assert records[49]['boxes'][1]==[802,676,957,843]
assert len(set(r['imageSHA256'] for r in records))==57
dest=p.parent/'tree-55-dev-20261218.zip'
if not dest.exists():
 with zipfile.ZipFile(dest,'x') as bundle:
  for key in sorted(files):
   info=zipfile.ZipInfo(key)
   info.create_system=0
   bundle.writestr(info,files[key])
with zipfile.ZipFile(dest) as bundle:
 assert bundle.testzip() is None and bundle.namelist()==sorted(files)
 for key in files: assert bundle.read(key)==z.read(key)
 assert sorted(k for k in z.namelist() if k.startswith('tree/valid/'))==sorted(k for k in files if k.startswith('tree/valid/'))
result=dict(source=archive,subset=sha(dest.read_bytes()),counts=dict(counts),status='DEVELOPMENT_ONLY_PENDING_INDEPENDENT_REVIEW',sourceRows=records)
report=Path('Reports/tree-scope-20261218/audit.json')
report.parent.mkdir(parents=True,exist_ok=True)
data=json.dumps(result,indent=2).encode()+b'\n'
if not report.exists():
 with report.open('xb') as f: f.write(data)
assert report.read_bytes()==data
print(counts,result['subset'],sha(data))

