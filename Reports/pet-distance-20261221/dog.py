from pathlib import Path
import hashlib,json,shutil
from PIL import Image
d=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cat,dog=[load(d/f'v{v}/evidence.json') for v in (3,4)]
a,b=[load(d/e['run']/'source-input.json')['payloadFiles'] for e in (cat,dog)]
assert len(a)==len(b)==1860 and [i['path'] for i,j in zip(a,b) if i!=j]==['Assets/Editor/ParkBridgeRouteChecks.cs']
assert dog['actor']==cat['actor']==sha(Path('Assets/Scripts/MagicMR/ParkActor.cs'))
root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('park-bridge-route-checks-'+dog['run'])
for n in ('pet-repeat.png','pet-retracked.png'):shutil.copyfile(root/n,d/'v4'/n)
rec=load(d/'v4/pixels.json')
frames=[]
for i in range(1,19):
 p=root/f'heart-{i}.png'
 assert sha(p)==rec['hashes'][p.name]
 with Image.open(p) as im:
  frames.append(im.convert('RGB').crop((430,130,630,310)).resize((400,360),Image.Resampling.NEAREST))
frames[0].save(d/'dog.gif',save_all=True,append_images=frames[1:],duration=[100]*17+[500],loop=0,disposal=2)
print([min(x) for x in rec['individual'].values()])
assert all(min(x)>0 for x in rec['individual'].values())
