from pathlib import Path
from PIL import Image,ImageDraw
from zipfile import ZipFile
import json,hashlib,io
def sha(b):return hashlib.sha256(b).hexdigest()
base=Path('Reports/plant-interior-20261218')
audit=json.loads((base/'audit.json').read_bytes())
assert sha((base/'labels.zip').read_bytes())==audit['labels'] and not audit['conflicts']
out=Path('.codex-tmp/plant-distant')
out.mkdir(exist_ok=True)
with ZipFile(base/'labels.zip') as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==10
 meta=z.read('plant-interior-20261218.json')
 assert sha(meta)==audit['manifest'] and meta==Path('TrainingData/plant-interior-20261218.json').read_bytes()
 assert json.loads(z.read('plant/data.yaml').decode().split('names: ')[1])==['PottedPlant']
 for i,r in enumerate(json.loads(meta)['records']):
  raw=Path(r['path']).read_bytes()
  assert sha(raw)==r['sha256']
  im=Image.open(io.BytesIO(raw)).convert('RGB')
  draw=ImageDraw.Draw(im)
  w,h=im.size
  lines=z.read('plant/train/labels/interior-'+r['id']+'.txt').decode().splitlines()
  for line,box in zip(lines,r['boxes'],strict=True):
   c,x,y,a,b=map(float,line.split())
   rect=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
   assert c==0 and ['PottedPlant',*rect]==box
   draw.rectangle([rect[0],rect[1],rect[2]-1,rect[3]-1],outline='#ff2090',width=1)
  if i%4==0:page=Image.new('RGB',(1000,800),'#182026')
  u=i%2*500;v=i%4//2*400
  page.paste(im,(u,v+21))
  ImageDraw.Draw(page).text((u,v+3),r['id']+'  '+str(len(lines)),fill='white')
  if i%4==3:page.save(out/f'check{i//4}.jpg',quality=95)
