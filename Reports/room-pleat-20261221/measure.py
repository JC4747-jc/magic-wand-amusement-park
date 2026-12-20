from pathlib import Path
import hashlib,json,re
from PIL import Image
import numpy as np
d=Path(__file__).parent
result={}
sheet=Image.new('RGB',(960,512))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for row,tag in enumerate(['baseline','r2']):
 prefix=d.parent/'room-filament-20261221'/'r3' if row==0 else d/tag
 e=json.loads(Path(str(prefix)+'-checks.json').read_bytes())
 out=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-'+e['run'])
 trace=Path(str(prefix)+'-trace.txt')
 assert sha(trace)==e['hashes']['trace.txt']
 lines=trace.read_text().splitlines()
 lamps=[l for l in lines if l.startswith('LampSample ')]
 assert len(lamps)>=15 and all('tracked=True' in l for l in lamps)
 replies=[int(re.search('replies=([0-9]+)',l)[1]) for l in lamps]
 assert max(replies)>min(replies)
 records=[l.split() for l in lines if l.startswith('View ')]
 b=[x for x in records if x[1].startswith('view-2')]
 c=[x for x in records if x[1].startswith('view-3')]
 assert len(b)>=20 and len(c)==len(lamps) and all(float(x[-2])==1 for x in c)
 for steps,index in [(b,-2),(c,-1)]:
  seq=[float(x[index]) for x in steps]
  assert seq==sorted(seq) and seq[-1]==1 and seq[0]<.5
 assert any(x[3]=='held' and x[5]=='1536' for x in b)
 frames=[]
 rows=[]
 for x in records:
  path=out/x[1]
  assert sha(path)==e['hashes'][path.name]
  im=Image.open(path).convert('RGBA')
  assert im.size==(640,640) and im.getpixel((630,630))[3]==0
  frames.append(im.crop((323,194,543,414)).convert('RGB').resize((660,660),Image.Resampling.LANCZOS))
  if x in c and float(x[2])>=.60 and float(x[-1])==1:
   region=np.asarray(im)[275:300,428:480]
   mask=(region[:,:,:3].max(axis=2)>135)&(region[:,:,3]>50)
   import cv2
   count,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8)
   fragments=sum(int(z[-1]) for z in stats[1:] if z[-1]<=4)
   rows.append([x[1],float(x[2]),int(mask.sum()),int(mask.any(axis=1).sum()),fragments])
 assert len(rows)>=6
 for i,t in enumerate([.62,.72,.85,.96]):
  name=min(rows,key=lambda x:abs(x[1]-t))[0]
  shot=Image.open(out/name).convert('RGB').crop((408,218,498,314)).resize((240,256),Image.Resampling.NEAREST)
  sheet.paste(shot,(240*i,256*row))
 data=dict(samples=rows,meanFragmentPixels=np.mean([x[4] for x in rows]),meanPixels=np.mean([x[2] for x in rows]),meanRows=np.mean([x[3] for x in rows]),viewFrames=len(frames),repliesDuringLamp=[min(replies),max(replies)],maxLoggedGap=e['maxLoggedHandGap'],minFreeGiB=e['minFreeGiB'],shader=e['shaderHash'],editor=e['testHash'])
 result[tag]=data
 print(tag,{k:v for k,v in data.items() if k not in ('samples','shader','editor')})
times=[float(x[2]) for x in records]
intervals=[int(2000*(v-u)) if v>u else 400 for u,v in zip(times,times[1:])]+[900]
frames[0].save(d/'lake-lamp.gif',save_all=True,append_images=frames[1:],duration=intervals,loop=0,disposal=2)
sheet.save(d/'tips.png')
(d/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
