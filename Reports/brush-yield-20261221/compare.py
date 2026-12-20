from pathlib import Path
import json,sys,hashlib
from PIL import Image
import numpy as np
d=Path(__file__).parent
base=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')
sheet=Image.new('RGB',(960,320*len(sys.argv[1:])))
reports={}
assert sys.argv[1:]==['baseline','r1','r2']
o=d.parent/'brush-readback-20261221'
reference={}
for row,tag in enumerate(sys.argv[1:]):
 folder=d if row else o
 tag=tag if row else 'r3'
 data=json.loads((folder/(tag+'-checks.json')).read_bytes())
 frames=base/('park-plant-chain-checks-'+data['run'])
 trace=(folder/(tag+'-trace.txt')).read_text()
 assert hashlib.sha256((folder/(tag+'-trace.txt')).read_bytes()).hexdigest()==data['hashes']['trace.txt']
 similarities=[]
 batches=[l.split() for l in trace.splitlines() if l.startswith('CaptureBatch ')]
 assert [b[1] for b in batches]==['cube','ring','flower']+(['brush'] if row else [])
 if row:
  hand=[x.split() for x in trace.splitlines() if x.startswith('BrushHand ')]
  assert len(hand)==1 and int(hand[0][2])>int(hand[0][1]) and float(hand[0][3])>0
  assert 'restored=2048' in trace and 'Fresh B restarted' in trace
 assert all(b[2]=='True' for b in batches)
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
    similarities.append(float(same))
    assert same>.75,(name,same)
   counts.append(int(a.sum()))
   assert 5000<a.sum()<50000 and a[215:300,140:185].sum()>500 and a[:30].sum()<500,(name,a.sum(),im.getbbox())
   if name in ['flower-flow-00.png','flower-flow-09.png','brush-18.png']:
    sheet.paste(im.convert('RGB'),(320*['flower-flow-00.png','flower-flow-09.png','brush-18.png'].index(name),320*row))
 assert len(counts)==96
 reports['baseline' if row==0 else tag]=dict(minMaskIoU=min(similarities,default=None),hand=hand if row else [],batches=batches,gap=data['maxLoggedHandGap'],count=len(counts),coverage=[min(counts),max(counts)])
 print(tag,reports['baseline' if row==0 else tag])
sheet.save(d/'compare.png')
(d/'timing.json').write_text(json.dumps(reports,indent=2)+'\n')
