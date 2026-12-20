from pathlib import Path
import json,hashlib,subprocess
from PIL import Image
d=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
rev='a63bd30629b784070bfb12e96daba5664f8f4b99'
actor=Path('Assets/Scripts/MagicMR/ParkActor.cs')
editor=Path('Assets/Editor/CalibratedRoomMagicChainChecks.cs')
data={}
sheet=Image.new('RGB',(1000,720))
for tag in ('r2','r3','r4'):
 run=d.name+'-room-'+tag
 root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-'+run)
 t=d/(tag+'-trace.txt')
 assert sha(t)==sha(root/'trace.txt')
 rows={r['path']:r['sha256'] for r in read(d/run/'source-input.json')['payloadFiles']}
 assert len(rows)==1864
 for f in (actor,editor):
  if tag=='r2' and f==actor:expected=hashlib.sha256(subprocess.check_output(['git','show',rev+':'+f.as_posix()])).hexdigest()
  else:expected=sha(f if tag=='r4' else d/(f.stem+'-r3.txt'))
  assert rows[f.as_posix()]==expected
 shots=[l.split() for l in t.read_text().splitlines() if l.startswith('Recast ')]
 item=dict(trace=sha(t),input=sha(d/run/'source-input.json'),actor=rows[actor.as_posix()],editor=rows[editor.as_posix()],stages=shots)
 data[tag]=item
 if tag=='r2':
  assert len(shots)==4 and shots[3][5]=='0'
  assert 'Candy stopped or restarted at recast stage 4' in (d/'r2-result.txt').read_text()
  continue
 checks=read(d/(tag+'-checks.json'))
 assert sha(t)==checks['hashes']['trace.txt']
 assert [int(x[1]) for x in shots]==list(range(1,9))
 assert [int(x[5]) for x in shots]==[24]*6+[0,24]
 assert len({x[6] for x in shots[:6]})==1 and float(shots[7][6])>float(shots[0][6])
 assert all(x[3:5]==['1.000','1.000'] for x in shots)
 item.update(replies=checks['responses'],minimumGiB=checks['minFreeGiB'],over100=checks['maxLoggedHandGap'])
 if tag=='r4':
  names=['recast-'+str(i) for i in range(1,9)]+['instant-4','instant-5','instant-6','rain-24']
  for i,name in enumerate(names):
   f=root/(name+'.png')
   assert sha(f)==checks['hashes'][f.name]
   im=Image.open(f).convert('RGB').crop((320,118,570,358))
   sheet.paste(im,(250*(i%4),240*(i//4)))
sheet.save(d/'recast.png')
(d/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
