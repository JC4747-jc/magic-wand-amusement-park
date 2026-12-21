from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='f75e86621c560afd25afb609082ab4961e83aca1'
images=[]
runs=[]
for v,num in enumerate([3,4],1):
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
  if v==1: baseline=inputs
  else:assert [a['path'] for a,b2 in zip(baseline,inputs) if a!=b2]==['Assets/Resources/MagicMR/SwanLakeWindow.shader']
  for item in inputs:
   if item['path']=='Assets/Editor/CalibratedRoomMagicChainChecks.cs':
    assert sha(d/'capture.cs.txt')==item['sha256']
    continue
   if v>=2 and item['path']=='Assets/Resources/MagicMR/SwanLakeWindow.shader':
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
  if v==2:shutil.copyfile(out/f'layers-{i}-0.png',d/f'angle-{i}.png')
 def pixels(name):return np.asarray(Image.open(out/(name+'.png')))
 pic=pixels('ripple-0')
 assert pic.shape==(800,960,4)
 mask=pic[:,:,3]>120
 iso=mask.copy()
 for k in (0,1):
  for step in (-1,1):iso&=~np.roll(mask,step,axis=k)
 area=int(mask[:530].sum())
 noise=int(iso[:530].sum())
 assert abs(pixels('ripple-3').astype(int)-pic).max(2).astype(bool).sum()<500
 print(num,len(B),len(C),angles,area,noise)
 if v==1:
  prev=pic
  stages=[12,25,37,50,62,75,87,100]
  before=[pixels('ripple-open-'+str(k)) for k in stages]
 else:
  endDiff=abs(prev.astype(int)-pic.astype(int))
  assert not endDiff[:,:,3].any() and endDiff.max()<=1
  sheet=Image.new('RGB',(4*230,2*400))
  changes={}
  for idx,(k,x) in enumerate(zip(stages,before)):
   y=pixels('ripple-open-'+str(k))
   assert np.array_equal(x[:,:,3],y[:,:,3])
   diff=y.astype(int)-x.astype(int)
   assert diff.min()>=0
   changes[k]=int((diff.max(2)>5).sum())
   if k==100:assert diff.max()<=1
   else:assert changes[k]>50
   if idx in (1,2,4,5):
    for j,z in enumerate([x,y]):
     sheet.paste(Image.fromarray(z).convert('RGB').crop((250,0,710,800)).resize((230,400),Image.Resampling.LANCZOS),((1,2,4,5).index(idx)*230,j*400))
  print(changes)
  sheet.save(d/'spell.png')
 runs.append(dict(run=run,angles=angles,area=area,isolated=noise,free=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*[out/a[1] for a in rows],*out.glob('layers-*.png'),*out.glob('ripple-*.png')]}))
base=read(d.parent/'android-animation-20261221/before.json')
assert len(base)==1840 and base=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
frames=[]
durations=[]
for block in (B,C):
 for idx,row in enumerate(block):
  frames.append(frame(row).crop((215,155,570,470)).resize((568,504),Image.Resampling.LANCZOS))
  durations.append(round(1000*(float(block[idx+1][2])-float(row[2]))) if idx+1<len(block) else (500 if block is B else 850))
assert min(durations)>0
frames[0].save(d/'room.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2)
for f in ['trace.txt','result.txt','ripple-0.png','ripple-open-62.png']:shutil.copyfile(out/f,d/f)
(d/'evidence.json').write_text(json.dumps(dict(source=parent,changedPixels=changes,endOneLevelPixels=int(endDiff.max(2).sum()),runs=runs,restored=len(base),shader=sha(P('Assets/Resources/MagicMR/SwanLakeWindow.shader'))),indent=2)+'\n')