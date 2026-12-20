from pathlib import Path
import json,hashlib
from PIL import Image
d=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data={}
sheet=Image.new('RGB',(960,960))
for row,tag in enumerate(('r2','r3','r4')):
 e=json.loads((d/(tag+'-checks.json')).read_bytes())
 t=d/(tag+'-trace.txt')
 assert sha(t)==e['hashes']['trace.txt']
 lines=t.read_text().splitlines()
 capture,=[l.split() for l in lines if l.startswith('RoomCapture ')]
 hands=[l.split() for l in lines if l.startswith('RoomHand ')]
 frame=int(capture[1])
 after=next(l for l in hands if int(l[1])>frame)
 assert after[4]=='True'
 if row:assert float(capture[3])==0 and any(int(l[1])==frame for l in hands)
 ms=list(map(float,capture[4:]))
 root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-'+e['run'])
 for i,name in enumerate(('recognized-room-effects.png','room-main.png','swan-lake-wall.png')):
  p=root/name
  assert sha(p)==e['hashes'][name]
  im=Image.open(p)
  assert im.size==((1024,1024) if i==1 else (960,800))
  im.thumbnail((320,320))
  sheet.paste(im.convert('RGB'),(i*320,row*320))
 data[tag]=dict(overview=ms[0],main=ms[1],wallAndChecks=ms[2],total=round(sum(ms),3),
  handAge=round(float(capture[3])*1000,3),nextHandInterval=round(float(after[3])*1000,3),
  maxFinalStageInterval=round(max(float(l[3]) for l in hands)*1000,3),samples=len(hands),
  gapsOver100=[l for l in lines if l.startswith('Hand sample cadence gap ')],
  replies=e['responses'],minFreeGiB=e['minFreeGiB'])
 print(tag,data[tag])
sheet.save(d/'views.png')
(d/'timing.json').write_text(json.dumps(data,indent=2)+'\n')
