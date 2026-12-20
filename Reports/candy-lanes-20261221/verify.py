from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='3e8251e1efbb32a5cacade9e9173323c46904d2e'
sheet=Image.new('RGB',(1152,800))
runs=[]
for v,num in enumerate([1,2],1):
 run=d.name+'-r'+str(num)
 b=d/run
 log=d.parent/'bridge-room-chain-20261122'/run
 m=read(b/'source-input.json')
 project=P(m['candidateRoot'])
 out=project/'.codex-tmp'/('bridge-room-chain-checks-'+run)
 r=read(log/'resources.json')
 assert r['passed'] and not r['guardStop'] and sha(b/'source-input.json')==r['sourceMetadataSha256'].lower()
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 fixture=d.parent/'room-passthrough-20261123-v2/editor-input.json'
 assert sha(fixture)==m['replayBinding'].lower()
 for item in read(fixture)['fixtureFiles']:
  assert sha(project/'.codex-tmp/park-room-chain-fixture'/item['path'])==item['sha256'].lower()
 for item in read(b/'staged-delta.json'):
  p=project/item['path']
  assert (sha(p) if p.exists() else None)==item['oldSha256']
 assert r['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
 inputs=m['payloadFiles']
 assert len(inputs)==len({i['path'] for i in inputs})==1864
 with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
  for item in inputs:
   if item['path']=='Assets/Editor/CalibratedRoomMagicChainChecks.cs' or (v==2 and item['path']=='Assets/Scripts/MagicMR/ParkActor.cs'):
    assert sha(P(item['path']))==item['sha256']
    continue
   proc.stdin.write((parent+':'+item['path']+'\n').encode())
   proc.stdin.flush()
   _,kind,size=proc.stdout.readline().split()
   assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==item['sha256'],item['path']
   assert proc.stdout.read(1)==b'\n'
  proc.stdin.close()
  assert proc.wait()==0
 rows=[l.split() for l in (out/'trace.txt').read_text(encoding='utf-8-sig').splitlines() if l.startswith('View ')]
 B=[a for a in rows if a[1].startswith('view-2')]
 C=[a for a in rows if a[1].startswith('view-3')]
 assert set(x[3] for x in B)=={'idle','photo','gather','held','release'}
 assert all(int(a[5])==1536 for a in B if a[3] in ['gather','held','release'])
 for block,k in [(B,6),(C,7)]:
  vals=[float(x[k]) for x in block]
  assert vals==sorted(vals) and vals[0]==0 and vals[-1]>.95
 assert all(float(a[6])==1 for a in C)
 def frame(a):return Image.open(out/a[1]).convert('RGB')
 assert len(C)>=18 and len(B)>=26
 trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
 assert 'Candy 48 frames: peak=24' in trace and 'timeout cleared' in trace
 data=[list(map(int,l.split()[1:])) for l in trace.splitlines() if l.startswith('RainSpacing ')]
 assert [x[0] for x in data]==list(range(49))
 files=[out/f'candy-{n:02}.png' for n in range(1,49)]
 frames=[Image.open(p).convert('RGB').resize((384,400)) for p in files]
 for j,n in enumerate([19,28,47]):sheet.paste(frames[n-1],(384*j,400*(v-1)))
 totals=np.sum(data,axis=0).tolist()[1:]
 print(run,totals,min(x['freeRAMGiB'] for x in r['samples']))
 runs.append(dict(run=run,frames=data,totals=totals,hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*files]}))
assert runs[1]['totals'][0]>=runs[0]['totals'][0]*.95 and runs[1]['totals'][1]<runs[0]['totals'][1]*.5
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
sheet.save(d/'comparison.png')

for f in ['trace.txt','result.txt']:shutil.copyfile(out/f,d/f)
frames[0].save(d/'rain.gif',save_all=True,append_images=frames[1:],duration=50,loop=0)
(d/'evidence.json').write_text(json.dumps(dict(source=parent,columns=['frame','large','close'],runs=runs),indent=2))
