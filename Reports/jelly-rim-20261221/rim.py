from pathlib import Path
from PIL import Image,ImageChops
import json,hashlib
d=Path(__file__).parent
e=json.loads((d/'evidence.json').read_bytes())
def load(tag):
 p=d/(tag+'.png')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==e['exit']['pictures'][p.name]['sha256']
 return Image.open(p).convert('RGB')
def measure(im,threshold):
 pixels={(i%400,i//400) for i,c in enumerate(im.get_flattened_data()) if max(c)>=threshold}
 total=len(pixels)
 blobs=[]
 while pixels:
  todo=[pixels.pop()]
  size=0
  while todo:
   x,y=todo.pop()
   size+=1
   for a in (x-1,x,x+1):
    for b in (y-1,y,y+1):
     if (a,b) in pixels:
      pixels.remove((a,b))
      todo.append((a,b))
  blobs.append(size)
 return dict(lit=total,small=sum(1 for v in blobs if v<=8),largest=max(blobs))
report={}
for view in ['front','side','below']:
 old,new=load(view+'-old'),load(view)
 diff=ImageChops.difference(old,new)
 assert diff.getbbox()
 report[view]=dict(bounds=diff.getbbox(),changed=sum(max(c)>0 for c in diff.get_flattened_data()),samples={t:[measure(im,t) for im in (old,new)] for t in [16,32,64]})
 print(view,report[view])
(d/'rim.json').write_text(json.dumps(report,indent=2))
