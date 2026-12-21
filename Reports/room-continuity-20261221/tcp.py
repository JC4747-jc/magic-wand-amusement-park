from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='17516600cf99d0f04b0886bd14ab2117b4b86375'
images=[]
runs=[]
for v,num in enumerate([5],1):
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
 assert len(inputs)==len({i['path'] for i in inputs})==1866
 with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
  for item in inputs:
   if item['path']=='Assets/Editor/CalibratedRoomMagicChainChecks.cs':
    assert sha(d.parent/'room-scrub-20261221/capture.cs.txt')==item['sha256']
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
 assert 'corner alpha=0.0000' in trace and 'old B/C/D and the manual plane remained cleared' in trace
 angles={}
 for i in [0,35,52]:
  a,wall,c=[np.array(Image.open(out/f'layers-{i}-{k}.png'),int) for k in range(3)]
  mask=(wall[:,:,3]>220)&(c[:,:,3]>80)
  changed=(abs(a-wall).max(2)>6)&mask
  assert mask.sum()==0 if i==0 else mask.sum()>2000 and changed.sum()>.99*mask.sum()
  assert not np.any(a[:10,:,3])
  angles[i]=[int(mask.sum()),int(changed.sum())]
 assert 'All four effects coexisted;' in trace and 'Explicit stale hand interrupted' in trace
 base=read(d.parent/'android-spell-20261221/before.json')
 assert len(base)==1840 and base=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
 for name in ['result.txt','trace.txt','layers-0-0.png','layers-35-0.png']:shutil.copyfile(out/name,d/('tcp-'+name))
 evidence=dict(parent=parent,run=run,inputs=len(inputs),restored=len(base),angles=angles,free=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',d.parent/'room-scrub-20261221/capture.cs.txt',*out.glob('layers-*.png'),*[out/a[1] for a in B+C] ]})
 (d/'tcp.json').write_text(json.dumps(evidence,indent=2)+'\n')
 print(len(B),len(C),angles,evidence['free'])
