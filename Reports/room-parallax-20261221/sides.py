from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
d=Path(__file__).parent
tag=sys.argv[1]
e=json.loads((d/f'room-{tag}-checks.json').read_bytes())
out=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('bridge-room-chain-checks-'+e['run'])
def raw(name):
 b=(out/name).read_bytes()
 assert hashlib.sha256(b).hexdigest()==e['hashes'][name]
 return out/name
def im(name):return Image.open(raw(name)).convert('RGBA')
trace=[l.split() for l in raw('trace.txt').read_text().splitlines() if l.startswith('Triple ')]
assert [r[1] for r in trace]==['palm','arc','wall']
sheet=Image.new('RGB',(3*300,3*208))
full=Image.new('RGB',(3*430,440))
report={'frames':trace,'layers':[],'flight':{}}
def box(mask):
 y,x=mask.nonzero()
 assert x.size>0
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
for col,side in enumerate([-1,0,1]):
 for j,(_,stage,frame,t,ref,count,window) in enumerate(trace):
  assert int(count)==1536 and (j!=2 or 0<float(window)<1)
  img=im(f'side-{stage}-{side}.png')
  if side==0:assert np.array_equal(img,im(ref))
  sheet.paste(img.convert('RGB').crop((265,233,565,441)),(300*col,208*j))
  r,g,b,a=np.array(img,dtype='i').transpose(2,0,1)
  mask=(g>130)&(b>160)&(b-r>36)&(np.arange(640)>255)
  report['flight'].setdefault(stage,[]).append(dict(side=side,pixels=int(mask.sum()),box=box(mask)))
 def layer(name):return im(f'view-{side}-{name}.png')
 base=np.array(layer('neither'),dtype='i')
 def isolate(name):
  diff=np.abs(np.array(layer(name),dtype='i')-base)
  return diff.max(axis=2)>12
 jelly=isolate('no-lake')
 lake=isolate('no-lamp')
 jb,lb=box(jelly),box(lake)
 assert jelly.sum()>400 and lake.sum()>2000
 report['layers'].append(dict(side=side,jelly=jb,lake=lb,jellyPixels=int(jelly.sum()),lakePixels=int(lake.sum()),overlap=int((lake&jelly).sum()),gapX=jb[0]-lb[2]))
 imfull=layer('full')
 assert np.array(imfull)[0,-1,3]<6
 full.paste(imfull.convert('RGB').crop((471,267,901,707)),(430*col,0))
sheet.save(d/f'flight-{tag}.png')
full.save(d/f'layers-{tag}.png')
(d/f'sides-{tag}.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['layers'])
