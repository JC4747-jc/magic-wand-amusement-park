from pathlib import Path
from PIL import Image
import numpy as np, json, hashlib, shutil
d=Path(__file__).parent
base=Path("D:/MagicMRSourceCandidate/20261120/.codex-tmp")
old,new=[base/("park-plant-chain-checks-"+s) for s in ("bridge-cooldown-20261221-plant-r1", "plant-touch-20261221-plant-r2")]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixels(p):return np.asarray(Image.open(p).convert("RGB"),dtype=np.int16)
def compare(name):
 a,b=pixels(old/name),pixels(new/name)
 if name.startswith("point"):a,b=a[200:400,300:650],b[200:400,300:650]
 else:a,b=a[65:204,75:260],b[65:204,75:260]
 def blue(img):
  r,g,b=img.transpose(2,0,1)
  return int(((g>145)&(b>150)&(g>r+30)).sum())
 return dict(before=sha(old/name),after=sha(new/name),delta=int((np.abs(a-b).max(2)>20).sum()),cyan=[blue(a),blue(b)])
frames=[f"brush-{i:02}.png" for i in range(36)]
active,rest=["point-flower-brush-"+x+".png" for x in ("active","rest")]
data={n:compare(n) for n in frames+[active,rest]}
print(data[active],data[rest])
print([(data[n]["delta"],data[n]["cyan"][1]) for n in frames])
assert data[active]["cyan"]==[0,971] and data[rest]["cyan"]==[0,0]
assert all(data[n]["cyan"]==[0,0] for n in frames[33:])
assert all(data[n]["cyan"][1]>0 for n in frames[:26])
for name in [frames[6],frames[22],frames[35],rest]:shutil.copyfile(new/name,d/name)
(d/"comparison.json").write_text(json.dumps(data,indent=2))

