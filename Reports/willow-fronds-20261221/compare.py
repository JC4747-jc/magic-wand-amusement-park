from pathlib import Path
from PIL import Image
import hashlib,sys,json
import numpy as np
d=Path(__file__).parent
root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')
prior=root/'miti360-hci-willow-willow-clock-20261221-willow-r2'
now=root/('miti360-hci-willow-'+d.name+'-willow-r'+sys.argv[1])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
images=['main-natural','main-dark']
data={}
sheet=Image.new('RGB',(512,576))
def load(folder,n):
 f=folder/(n+'.png')
 return Image.open(f).convert('RGB').crop((240,212,496,500))
ref=np.asarray(load(prior,images[0]),float)
r,g,b=ref.transpose(2,0,1)
twigs=(r>g+4)&(g>b+3)&(r>25)
leaves=(g>r+4)&(g>b)
twigs[240:,:65]=False
leaves[240:,:65]=False
assert twigs.sum()>1000 and leaves.sum()>8000
for j,n in enumerate(images):
 masks={}
 for i,folder in enumerate((prior,now)):
  img=load(folder,n)
  sheet.paste(img,(256*i,288*j))
  rgb=np.asarray(img,float)
  y=rgb@[.2126,.7152,.0722]
  masks[['before','after'][i]]=dict(sha256=sha(folder/(n+'.png')),leaf=float(y[leaves].mean()),wood=float(y[twigs].mean()),high=float((y[leaves|twigs]>245).mean()))
 assert masks['after']['high']==0
 assert all(masks['after'][k]>masks['before'][k] for k in ('leaf','wood'))
 data[n]=masks
print(data)
sheet.save(d/'fronds.png')
(d/'contrast.json').write_text(json.dumps(data,indent=2))
