from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='805c555984dbb9fc0d8298502a8a11323692ac0c'
images=[]
runs=[]
for v,num in enumerate([2],1):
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
    assert sha(d/'capture.cs.txt')==item['sha256']
    continue
   if item['path'] in ('Assets/Editor/RoomSpellPreview.cs','Assets/Editor/RoomSpellPreview.cs.meta','Assets/Scripts/MagicMR/RoomPhotoTransfer.cs'):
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
 assert 'corner alpha=0.0000' in trace and 'old B/C/D and the manual plane remained cleared' in trace
 angles={}
 for i in [0,35,52]:
  a,wall,c=[np.array(Image.open(out/f'layers-{i}-{k}.png'),int) for k in range(3)]
  mask=(wall[:,:,3]>220)&(c[:,:,3]>80)
  changed=(abs(a-wall).max(2)>6)&mask
  assert mask.sum()==0 if i==0 else mask.sum()>2000 and changed.sum()>.99*mask.sum()
  assert not np.any(a[:10,:,3])
  angles[i]=[int(mask.sum()),int(changed.sum())]
 frames=[np.asarray(Image.open(out/f'scrub-{i}.png').convert('RGB')) for i in range(15)]
 sheet=Image.new('RGB',(1000,600))
 for i,x in enumerate(frames):
  assert x.shape==(640,640,3)
  assert (x.max(2)>80).sum()>200
  sheet.paste(Image.fromarray(x).resize((200,200),Image.Resampling.LANCZOS),(i%5*200,i//5*200))
 for a,b2 in [(1,6),(3,9),(7,10),(8,11),(7,12)]:
  assert np.array_equal(frames[a],frames[b2]),(a,b2)
 for a,b2 in [(4,5),(4,13),(3,14)]:
  assert (np.abs(frames[a].astype(int)-frames[b2]).max(2)>10).sum()>1000
 sheet.save(d/'preview.png')
 base=read(d.parent/'android-spell-20261221/before.json')
 assert len(base)==1840 and base=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
 for name in ['result.txt','trace.txt']:shutil.copyfile(out/name,d/name)
 evidence=dict(parent=parent,run=run,inputs=len(inputs),restored=len(base),angles=angles,free=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*out.glob('scrub-*.png')]},changes={x['path']:x['sha256'] for x in inputs if 'RoomSpellPreview' in x['path'] or 'RoomPhotoTransfer.cs' in x['path'] or 'CalibratedRoomMagicChainChecks.cs' in x['path']})
 (d/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 print(len(B),len(C),len(frames),evidence['free'])
