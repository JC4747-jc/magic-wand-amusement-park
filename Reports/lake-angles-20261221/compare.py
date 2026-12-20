from pathlib import Path as P
import numpy as np,json,sys,hashlib
from PIL import Image,ImageDraw
d=P(__file__).resolve().parent
tag='room-'+sys.argv[1]
e=json.loads((d/(tag+'-checks.json')).read_bytes())
out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('bridge-room-chain-checks-'+e['run'])
sheet=Image.new('RGB',(1024,6*206),'#10131b')
draw=ImageDraw.Draw(sheet)
data=[]
for i,style in enumerate((1,2)):
 for j,yaw in enumerate((-24,0,24)):
  top=206*(3*i+j)
  frames=[]
  for k,mode in enumerate(['before','both','lake','wash']):
   p=out/f'mask-{style}-{yaw}-{mode}.png'
   assert hashlib.sha256(p.read_bytes()).hexdigest()==e['hashes'][p.name]
   im=Image.open(p).convert('RGBA')
   frames.append(np.asarray(im,dtype=int))
   draw.text((256*k+8,top),f'{style}   {yaw:+}   {mode}',fill='white')
   sheet.paste(im.convert('RGB').resize((256,192)),(256*k,top+14))
  old,new,lake,wash=frames
  mask=lake[:,:,3]>=250
  def changed(f):return abs(f[:,:,:3]-lake[:,:,:3]).max(axis=2)>2
  a,b=changed(old),changed(new)
  vals=[int(t.sum()) for t in (mask,a&mask,b&mask,a&~mask,b&~mask)]
  assert vals[0]>15000 and vals[1]>0 and vals[2]==0
  assert vals[4]>.90*vals[3]>10000
  assert (wash[:,:,3]>0).sum()>10000
  print(style,yaw,vals)
  data.append([style,yaw,*vals])
sheet.save(d/'angles.png')
(d/'angles.json').write_text(json.dumps(data,indent=1)+'\n')
