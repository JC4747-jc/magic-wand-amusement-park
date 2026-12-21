from pathlib import Path as P
from PIL import Image
import numpy as np,json,hashlib
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sheet=Image.new('RGB',(3*150,2*110))
sources=[]
results=[]
for i,tag in enumerate(['r1','r2']):
 e=read(d/f'room-{tag}-checks.json')
 sources.append(read(d/e['run']/'source-input.json')['payloadFiles'])
 out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('bridge-room-chain-checks-'+e['run'])
 row=[]
 for col,layer in enumerate(read(d/f'sides-{tag}.json')['layers']):
  side=layer['side']
  p=out/f'view-{side}-no-lamp.png'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==e['hashes'][p.name]
  img=Image.open(p).convert('RGB')
  x0,y0,x1,y1=layer['lake']
  x=(x0+x1)//2
  sheet.paste(img.crop((x-75,453,x+75,563)),(150*col,110*i))
  # Same ROI in the static bird and mountain band. Exclude moving water and rim.
  a=np.asarray(img.convert('L'),dtype=float)[489:534,x-42:x+42]
  row.append(dict(side=side,meanGradient=round(float(np.hypot(*np.gradient(a)).mean()),3),gap=layer['gapX'],overlap=layer['overlap']))
 results.append(row)
diff=[x['path'] for x,y in zip(*sources,strict=True) if x!=y]
assert diff==['Assets/Resources/MagicMR/SwanLake.png.meta']
sheet.resize((900,440),Image.Resampling.NEAREST).save(d/'birds.png')
(d/'birds.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
