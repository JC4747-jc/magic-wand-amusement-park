from pathlib import Path
from PIL import Image,ImageChops
import json,sys,hashlib,shutil
d=Path(__file__).resolve().parent
v=sys.argv[1]
dest=d/('v'+v)
dest.mkdir(exist_ok=True)
run=d.name+'-BridgeRoutes-v'+v
root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('park-bridge-route-checks-'+run)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
e=json.loads((d/'evidence.json').read_bytes())
assert run==e['run']
for n in ['evidence.json','Pet-D.png']:shutil.copyfile(d/n,dest/n)
shutil.copyfile(root/'hearts.tsv',dest/'hearts.tsv')
rows=[r.split() for r in (root/'hearts.tsv').read_text().splitlines()]
assert len(rows)==18
def delta(a,b):
 diff=ImageChops.difference(a,b)
 return sum(max(rgb)>16 for rgb in diff.get_flattened_data())
counts={}
total=[]
for i,(n,t,k,elapsed) in enumerate(rows,1):
 assert int(n)==i and abs(float(t)-i*.1)<.075
 if i<=15:assert int(k)==24
 if i>=17:assert int(k)==0
 def load(s=''):return Image.open(root/f'heart-{i}{s}.png').convert('RGB').crop((440,130,620,310))
 im=load()
 total.append(delta(im,load('-off')))
 if i in (7,10,13):
  counts[i]=[delta(im,load('-omit-'+str(j))) for j in range(0,24,3)]
  shutil.copyfile(root/f'heart-{i}.png',dest/f'heart-{i}.png')
assert total[-2:]==[0,0]
print(total,counts)
(dest/'pixels.json').write_text(json.dumps(dict(total=total,individual=counts,hashes={f.name:sha(f) for f in root.glob('heart-*.png')}),indent=2)+'\n')
