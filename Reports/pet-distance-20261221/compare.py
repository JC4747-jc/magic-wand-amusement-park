from pathlib import Path
import hashlib,json,sys,shutil,subprocess
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
actor='Assets/Scripts/MagicMR/ParkActor.cs'
versions=[d/'v2',d/('v'+sys.argv[1])]
old,new=[load(p/'evidence.json') for p in versions]
assert old['parent']==new['parent'] and old['actor']==hashlib.sha256(subprocess.check_output(['git','show',old['parent']+':'+actor])).hexdigest()
assert new['actor']==sha(Path(actor))
a,b=[load(d/e['run']/'source-input.json')['payloadFiles'] for e in (old,new)]
assert len(a)==len(b)==1860 and [x['path'] for x,y in zip(a,b) if x!=y]==[actor]
roots=[Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('park-bridge-route-checks-'+e['run']) for e in (old,new)]
data=[load(p/'pixels.json') for p in versions]
frames=[]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for i in range(1,19):
 canvas=Image.new('RGB',(688,338),'#10171f')
 draw=ImageDraw.Draw(canvas)
 for j,root in enumerate(roots):
  p=root/f'heart-{i}.png'
  assert sha(p)==data[j]['hashes'][p.name]
  with Image.open(p) as im:
   canvas.paste(im.crop((439,148,609,294)).resize((340,292),Image.Resampling.NEAREST),(2+j*344,44))
  draw.text((18+344*j,9),['调整前','调整后'][j],fill=['#dfdeda','#9aefd8'][j],font=font)
 draw.text((284,10),f'{i/10:.1f} s',font=font,fill='white')
 if i in (3,7,10,13,18):canvas.save(d/f'pair-{i}.png')
 frames.append(canvas)
frames[0].save(d/'hearts.gif',save_all=True,append_images=frames[1:],duration=[100]*17+[500],loop=0,disposal=2)
for n in ('pet-repeat.png','pet-retracked.png'):shutil.copyfile(roots[1]/n,d/n)
def stats(rec):
 return [[sum(x>0 for x in xs),min(xs),sum(xs)] for xs in rec['individual'].values()]
result=dict(old=stats(data[0]),new=stats(data[1]))
print(result)
assert all(x[0]==8 and x[2]>y[2] for x,y in zip(result['new'],result['old']))
(d/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
