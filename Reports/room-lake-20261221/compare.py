from pathlib import Path as P
import json,hashlib
import numpy as np
from PIL import Image
d=P(__file__).resolve().parent
sheet=Image.new('RGB',(5*146,2*174))
proof={}
for j,tag in enumerate(['r2','r1']):
 e=json.loads((d/f'room-{tag}-checks.json').read_bytes())
 out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('bridge-room-chain-checks-'+e['run'])
 def load(name):
  f=out/name
  assert hashlib.sha256(f.read_bytes()).hexdigest()==e['hashes'][name]
  return Image.open(f).convert('RGB')
 rows=[l.split() for l in (out/'trace.txt').read_text().splitlines() if l.startswith('View view-2')]
 assert [*dict.fromkeys(r[3] for r in rows)]==['idle','photo','gather','held','release']
 assert rows[-1][3]=='idle' and float(rows[-1][6])==1 and int(rows[-1][5])==0
 assert all(int(r[5])==1536 for r in rows if r[3] in ('gather','held','release'))
 assert all(float(a[6])<=float(b[6]) for a,b in zip(rows,rows[1:]))
 frames=[load(r[1]).crop((366,249,512,423)) for r in rows]
 samples=[]
 for i,t in enumerate([.09,.91,1.16,1.36,1.85]):
  k=min(range(len(rows)),key=lambda k:abs(float(rows[k][4])-t))
  im=frames[k]
  sheet.paste(im,(146*i,174*j))
  r,g,b=np.array(im,dtype='i').transpose(2,0,1)
  samples.append(dict(seconds=float(rows[k][4]),cyan=int(((b>160)&(g>135)&(b-r>36)).sum())))
 stamps=np.array([float(r[2]) for r in rows])
 proof[tag]=dict(transfer=e['transfer'],samples=samples,maxCaptureGap=float(np.diff(stamps).max()),count=len(rows))
 if j:
  frames[0].save(d/'lake.gif',save_all=True,append_images=frames[1:],duration=list(np.rint(np.diff(stamps)*1000).astype(int))+[650],loop=0,disposal=2)
  load('room-main.png').crop((505,240,930,715)).save(d/'layers.png')
sheet.save(d/'comparison.png')
(d/'samples.json').write_text(json.dumps(proof,indent=2)+'\n')
print(proof)
