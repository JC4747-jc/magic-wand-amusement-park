from pathlib import Path
import json, hashlib, cv2
from PIL import Image
import numpy as np
d=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def samples(tag):
 e=json.loads((d/(tag+'-checks.json')).read_bytes())
 trace=d/(tag+'-trace.txt')
 assert sha(trace)==e['hashes']['trace.txt']
 root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-'+e['run'])
 assert e['testHash']==sha(d/'phase.cs.txt')
 assert e['shaderHash']==sha(d/'prior.shader.txt' if tag=='r3' else Path('Assets/MagicMR/NaturalJellyfish.shader'))
 shots={}
 for l in trace.read_text().splitlines():
  if not l.startswith('Sweep '):continue
  _,name,i,phase=l.split()
  assert sha(root/name)==e['hashes'][name]
  shots[int(i)]=(float(phase),Image.open(root/name).convert('RGBA').crop((424,210,516,322)))
 return shots
a,b=map(samples,['r3','r4'])
ids=sorted(a.keys() & b.keys())
assert len(ids)>=6
sheet=Image.new('RGB',(276*4,1344))
result=[]
for col,i in enumerate(ids):
 assert a[i][0]==b[i][0]
 stats=[]
 for row,im in enumerate((a[i][1],b[i][1])):
  sheet.paste(im.convert('RGB').resize((276,336),Image.Resampling.NEAREST),(276*(col%4),336*(row+2*(col//4))))
  pix=np.asarray(im)
  top=np.where(pix[:,:,3]>80)[0].min()
  roi=pix[top+36:top+69]
  assert len(roi)==33
  mask=(roi[:,:,3]>50)&(roi[:,:,:3].max(axis=2)>135)
  _,_,sizes,_=cv2.connectedComponentsWithStats(mask.astype('uint8'),connectivity=8)
  stats.append([int(top),int(mask.sum()),int((mask.sum(axis=1)<5).sum()),int(sum(s[-1] for s in sizes[1:] if s[-1]<=4))])
 result.append([i,a[i][0],*stats])
assert all(x[2][0]==x[3][0] for x in result)
print(result)
print(np.array([x[2:] for x in result]).sum(axis=0))
sheet.save(d/'pairs.png')
(d/'pairs.json').write_text(json.dumps(result,indent=2)+'\n')

