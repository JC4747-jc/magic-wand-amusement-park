import zipfile,io,hashlib,json
from pathlib import Path
p=Path('.codex-tmp/yolo-training/six-dev-644-r1-20261218.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='fda3e76d53f1b3e520af30628916414bcd571d75f00bc9053c42033d21d226cd'
z=zipfile.ZipFile(p)
from PIL import Image,ImageDraw,ImageOps
out=Path('.codex-tmp/plant-r1')
out.mkdir(exist_ok=True)
keys=sorted(k for k in z.namelist() if k.startswith('plant/') and '/images/' in k)
assert len(keys)==50 and z.testzip() is None
records=[]
for i,k in enumerate(keys):
 if i%9==0: page=Image.new('RGB',(960,840),'#20232a')
 raw=z.read(k)
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 label=z.read(k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
 boxes=[]
 short=[]
 w,h=im.size
 for row in label.decode().splitlines():
  c,x,y,a,b=map(float,row.split())
  r=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
  assert c==0 and 0<=r[0]<r[2]<=w and 0<=r[1]<r[3]<=h
  boxes.append(r)
  short.append(round(min(a*w,b*h)*640/max(w,h),2))
 records.append(dict(index=i,image=k,imageSHA256=hashlib.sha256(raw).hexdigest(),labelSHA256=hashlib.sha256(label).hexdigest(),size=[w,h],boxes=boxes))
 records[-1]['short640']=short
 thumb=ImageOps.contain(im,(318,256))
 tw,th=thumb.size
 for x,y,u,v in boxes:
  ImageDraw.Draw(thumb).rectangle((x*tw/w,y*th/h,u*tw/w,v*th/h),outline='#ff1977',width=2)
 X=i%3*320;Y=i%9//3*280
 page.paste(thumb,(X+(320-tw)//2,Y+21))
 ImageDraw.Draw(page).text((X+4,Y+2),f'{i} {Path(k).stem}  [{len(boxes)}]',fill='white')
 if i%9==8 or i==49:page.save(out/f'{i//9}.jpg',quality=94)
(out/'records.json').write_text(json.dumps(records,indent=2),encoding='utf8')
print(len(records),sum(len(x['boxes']) for x in records))
