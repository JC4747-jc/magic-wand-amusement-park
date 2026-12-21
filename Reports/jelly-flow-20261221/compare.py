from pathlib import Path
import json,hashlib
from PIL import Image
d=Path(__file__).parent
def sample(folder,phase):
 p=folder/('Room-C-'+phase+'.png')
 im=Image.open(p).convert('RGB')
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 record=json.loads((folder/'evidence.json').read_bytes())
 assert any(z['sha256']==h and z['file']==p.name for x in record['details'] for z in x['samples'])
 spans=[]
 counts=[]
 bright=total=0
 for y in range(116,145):
  row=[x for x in range(460,566) if max(im.getpixel((x,y)))>=50]
  if row:
   spans.append(row[-1]-row[0]+1)
   counts.append(1+sum(b-a>1 for a,b in zip(row,row[1:])))
   bright+=sum(min(im.getpixel((x,y)))>=225 for x in row)
   total+=len(row)
 assert len(spans)==29
 return dict(frame=h,width=sum(spans)/29,threeOrMore=sum(x>=3 for x in counts),nearWhite=bright,pixels=total)
data={folder.name:{phase:sample(folder,phase) for phase in ['peak','end']} for folder in [d.parent/'jelly-tips-20261221',d]}
print(data)
(d/'compare.json').write_text(json.dumps(data,indent=2))
