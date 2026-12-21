from pathlib import Path
import hashlib,json,subprocess
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
project=Path('D:/MagicMRSourceCandidate/20261120')
def sha(b):return hashlib.sha256(b).hexdigest()
def load(f):return json.loads((d/f).read_bytes())
old,new=load('old-evidence.json'),load('evidence.json')
rig='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
assert old['parent']==new['parent'] and old['hashes']['routes.cs.txt']==new['hashes']['routes.cs.txt']
assert old['rig']==sha(subprocess.check_output(['git','show',new['parent']+':'+rig]))
assert new['rig']==sha(Path(rig).read_bytes())
def diffInputs(a,b):
 assert len(a)==len(b)==1860
 return [x['path'] for x,y in zip(a,b) if x!=y]
assert diffInputs(*(load(e['run']+'/source-input.json')['payloadFiles'] for e in [old,new]))==[rig]
a,b=old['stretch'],new['stretch']
assert all(abs(p-q)<.0005 for p,q in zip(a['peak'],b['peak']))
assert all(x-y>.25 for x,y in zip(a['half'],b['half']))
assert b['firstRibbon']<a['firstRibbon']
def track(prefix):
 return [list(map(float,line.split())) for line in (d/(prefix+'stretch.tsv')).read_text().splitlines()]
u,v=track('old-'),track('')
def interpolate(rows,t,col):
 for x,y in zip(rows,rows[1:]):
  if x[1]<=t<=y[1] and y[1]>x[1]:
   return x[col]+(y[col]-x[col])*(t-x[1])/(y[1]-x[1])
 raise ValueError(t)
drop=max(abs(interpolate(u,t/100,k)-interpolate(v,t/100,k)) for k in (2,3,4,5) for t in range(46,100))
assert drop<.0005
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
frames=[]
for i in range(56):
 canvas=Image.new('RGB',(640,376),'#10171f')
 draw=ImageDraw.Draw(canvas)
 for j,e in enumerate([old,new]):
  p=project/('.codex-tmp/park-bridge-route-checks-'+e['run'])/f'pose-{i}.png'
  assert sha(p.read_bytes())==e['stretch']['frames'][p.name]
  with Image.open(p) as im:
   canvas.paste(im.crop((444,130,600,294)).resize((312,328),Image.Resampling.NEAREST),(4+j*320,44))
  draw.text((18+320*j,10),['调整前','调整后'][j],fill=['#dfdeda','#9aefd8'][j],font=font)
 draw.text((277,10),f'{i/10:.1f} s',font=font,fill='white')
 if i in (7,10,13,20,43,55):canvas.save(d/f'pair-{i}.png')
 frames.append(canvas)
frames[0].save(d/'stretch.gif',save_all=True,append_images=frames[1:],duration=[100]*55+[600],loop=0,disposal=2)
with Image.open(d/'stretch.gif') as im:
 for i in range(im.n_frames):im.seek(i);im.load()
summary=dict(oldHalf=a['half'],newHalf=b['half'],peak=b['peak'],maxDrift=b['drift'],maxInterpolatedReturnDifference=drop,oldLight=a['firstRibbon'],newLight=b['firstRibbon'],samples=[len(u),len(v)])
(d/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
