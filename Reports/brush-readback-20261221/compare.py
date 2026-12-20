from pathlib import Path
import json,sys,hashlib
from PIL import Image
import numpy as np
d=Path(__file__).parent
base=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')
sheet=Image.new('RGB',(960,320*len(sys.argv[1:])))
reports={}
assert sys.argv[1:]==['r1','r3']
bad=base/('park-plant-chain-checks-'+json.loads((d/'r2-checks.json').read_bytes())['run'])/'brush-00.png'
assert Image.open(bad).getbbox()==(0,0,214,12)
reports['r2']=dict(rejected=True,reason='Incorrect Y crop',firstBrush=hashlib.sha256(bad.read_bytes()).hexdigest())
reference={}
for row,tag in enumerate(sys.argv[1:]):
 data=json.loads((d/(tag+'-checks.json')).read_bytes())
 frames=base/('park-plant-chain-checks-'+data['run'])
 trace=(d/(tag+'-trace.txt')).read_text()
 batches=[l.split() for l in trace.splitlines() if l.startswith('CaptureBatch ')]
 assert len(batches)==3 and [b[1] for b in batches]==['cube','ring','flower']
 assert all(b[2]==str(tag!='r1') for b in batches)
 counts=[]
 for key,n in [('brush',36),('cube-flow',20),('ring-flow',20),('flower-flow',20)]:
  for i in range(n):
   name=f'{key}-{i:02}.png'
   p=frames/name
   assert hashlib.sha256(p.read_bytes()).hexdigest()==data['hashes'][name]
   im=Image.open(p)
   assert im.size==(320,320)
   a=np.array(im)[:,:,3]>50
   if row==0:reference[name]=a
   else:
    same=(a & reference[name]).sum()/(a | reference[name]).sum()
    assert same>.75,(name,same)
   counts.append(int(a.sum()))
   assert 5000<a.sum()<50000 and a[215:300,140:185].sum()>500 and a[:30].sum()<500,(name,a.sum(),im.getbbox())
   if name in ['flower-flow-00.png','flower-flow-09.png','brush-18.png']:
    sheet.paste(im.convert('RGB'),(320*['flower-flow-00.png','flower-flow-09.png','brush-18.png'].index(name),320*row))
 assert len(counts)==96
 reports[tag]=dict(batches=batches,gap=data['maxLoggedHandGap'],count=len(counts),coverage=[min(counts),max(counts)])
 print(tag,reports[tag])
sheet.save(d/'compare.png')
(d/'timing.json').write_text(json.dumps(reports,indent=2)+'\n')
