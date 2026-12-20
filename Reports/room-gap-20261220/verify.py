from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='e621ee8f81a6573a7e0e12df58c41250862a215f'
sheet=Image.new('RGB',(960,560))
runs=[]
for v,num in enumerate([1,3],1):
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
   if item['path']=='Assets/Editor/CalibratedRoomMagicChainChecks.cs' or num>=3 and item['path'] in ['Assets/Scripts/MagicMR/NaturalJellyfish.cs','Assets/MagicMR/NaturalJellyfish.shader']:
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
 for j,n in enumerate([.38,.46,.66,.96]):
  a=min(C,key=lambda a:abs(float(a[2])-n))
  sheet.paste(frame(a).crop((385,200,505,340)).resize((240,280)),(240*j,280*(v-1)))
 counts=[]
 for a in C:
  if float(a[2])<.62:continue
  arm=np.asarray(frame(a))[254:300,430:490].max(axis=2)
  counts.append([int((arm>135).sum()),int((arm>135).any(axis=1).sum())])
 assert len(counts)>=6
 import re
 trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
 assert 'corner alpha=0.0000' in trace
 gap,advanced=re.search(r'Hand gap ([.0-9]+)s, replies advanced (\d+), selected target tracked, lamp cleared',trace).groups()
 assert .15<float(gap)<.65 and int(advanced)>0
 readings=re.findall(r'LampSample (\S+) frameMs=([.0-9]+) readbackMs=([.0-9]+) replies=\d+ tracked=True',trace)
 assert [a[0] for a in readings]==[a[1] for a in C]
 peak=[max(float(a[k]) for a in readings) for k in (1,2)]
 warm=[]
 if num>=3:
  raw=(log/'unity.log').read_text(errors='replace')
  warm=re.findall(r'Jellyfish prepared=True warmMs=([.0-9]+)',raw)
  assert len(warm)==1 and 'Shader error in' not in raw
 print(num,gap,advanced,peak,warm)
 runs.append(dict(run=run,handGap=gap,advanced=advanced,peakSampleMs=peak,warmMs=warm,brightPixelsAndRows=counts,free=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*[out/a[1] for a in rows]]}))
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
sheet.save(d/'comparison.png')
for f in ['trace.txt','result.txt']:shutil.copyfile(out/f,d/f)
(d/'evidence.json').write_text(json.dumps(dict(source=parent,runs=runs),indent=2)+'\n')
