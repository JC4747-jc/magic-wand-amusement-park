from pathlib import Path as P
from PIL import Image
import numpy as np
import hashlib,json,subprocess,shutil
d=P(__file__).parent
parent='8b7990c1937de9bb699898b848f976fd7d49d23c'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(parent=parent,runs=[])
sheet=Image.new('RGB',(4*295,2*245))
for row,num in enumerate([2,3]):
 run=d.name+'-r'+str(num)
 b=d/run
 log=d.parent/'statue-effect-review-20261120'/run
 s=read(b/'source-input.json')
 project=P(s['candidateRoot'])
 out=project/'.codex-tmp'/('hci-bronze-playback-'+run)
 r=read(log/'resources.json')
 assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(b/'source-input.json')
 assert r['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
 inputs=s['payloadFiles']
 assert len(inputs)==len({x['path'] for x in inputs})==1858
 with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
  for item in inputs:
   if item['path']=='Assets/Editor/HciBronzePlaybackChecks.cs' or row and item['path']=='Assets/Scripts/MagicMR/ParkActor.cs':
    assert sha(P(item['path']))==item['sha256']
    continue
   proc.stdin.write((parent+':'+item['path']+'\n').encode())
   proc.stdin.flush()
   _,kind,size=proc.stdout.readline().split()
   assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==item['sha256'],item['path']
   assert proc.stdout.read(1)==b'\n'
  proc.stdin.close()
  assert proc.wait()==0
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS: saved ParkStatue BronzeBeast;')
 times=[float(v.split()[1]) for v in (out/'poses.txt').read_text().splitlines()]
 assert len(times)==12 and all(abs(t-.07-i*.08)<.05 for i,t in enumerate(times))
 frames=[]
 colors=[]
 for i in range(12):
  im=Image.open(out/f'pose-{i:02}.png').convert('RGB')
  assert im.size==(800,800)
  red,green,blue=np.asarray(im)[:300,:620].transpose(2,0,1)
  colors.append([int(((red>190)&(green>125)&(blue<110)).sum()),
                 int(((green>160)&(red<90)&(blue>100)).sum())])
  if i in [2,5,7,9]:
   tile=im.crop((0,60,800,724)).resize((295,245),Image.Resampling.LANCZOS)
   sheet.paste(tile,([2,5,7,9].index(i)*295,row*245))
  frames.append(im.resize((480,480),Image.Resampling.LANCZOS))
 report['runs'].append(dict(run=run,times=times,minFree=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',*sorted(out.glob('*.png')),*sorted(out.glob('*.txt'))]}))
 report['runs'][-1]['goldAndJadePixels']=colors
 if row:
  assert all(min(pair)>80 for pair in colors[1:9])
  assert sum(colors[9])<sum(colors[8]) and colors[-1]==[0,0]
 else:
  assert not any(map(sum,colors))
 if row:
  shutil.copyfile(out/'result.txt',d/'result.txt')
  frames[0].save(d/'stretch.gif',save_all=True,append_images=frames[1:],duration=430,loop=0)
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
sheet.save(d/'comparison.png')
(d/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('Verified both runs', [a['minFree'] for a in report['runs']])
