from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='32ada2f5e163cde7fe46f038b451ff45b4102a26'
images=[]
runs=[]
for v,num in enumerate([1,2,3],1):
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
  else:assert [a['path'] for a,b2 in zip(baseline,inputs) if a!=b2]==['Assets/MagicMR/NaturalJellyfish.shader']
  for item in inputs:
   if item['path']=='Assets/Editor/CalibratedRoomMagicChainChecks.cs':
    assert sha(d/'capture.cs.txt')==item['sha256']
    continue
   if v>=2 and item['path']=='Assets/MagicMR/NaturalJellyfish.shader':
    assert sha(d/'r2.shader.txt' if v==2 else P(item['path']))==item['sha256']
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
 metrics=[]
 pictures=[]
 for i in range(16):
  im,off=[Image.open(out/f'fringe-{i}-{k}.png').convert('RGBA') for k in [0,1]]
  assert im.size==(640,640) and im.getpixel((0,0))[3]==0
  a=np.array(im,dtype=int)
  mask=np.abs(a-np.array(off,dtype=int)).max(axis=2)>20
  y,x=np.where(mask)
  assert 400<x.min()<x.max()<523 and 210<y.min()<y.max()<278
  isolated=mask.copy()
  for k in (0,1):
   for step in (-1,1):isolated&=~np.roll(mask,step,axis=k)
  metrics.append([len(y),int(isolated.sum()),int((mask[:-1]&mask[1:]).sum()),int((mask&(a[:,:,3]>0)).sum())])
  pictures.append(im.convert('RGB').crop((394,190,526,322)).resize((396,396),Image.Resampling.NEAREST))
 images.append(pictures)
 if v==1:original=out
 near=[]
 for i in range(4):
  f=f'lamp-{i}.png'
  alpha=lambda folder:np.asarray(Image.open(folder/f))[:,:,3]
  near.append(int((alpha(out)!=alpha(original)).sum()))
 print('near alpha changes',near)
 if v==3:assert max(near)<100
 print(v,len(B),len(C),np.mean(metrics,axis=0),flush=True)
 runs.append(dict(run=run,nearAlphaChange=near,counts=metrics,free=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*[out/a[1] for a in rows],*out.glob('fringe-*.png'),*out.glob('lamp-*.png')]}))
base=read(d.parent/'android-animation-20261221/before.json')
assert len(base)==1840 and base=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
from PIL import ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
frames=[]
for i in range(16):
 pic=Image.new('RGB',(804,440),'#10171f')
 draw=ImageDraw.Draw(pic)
 for k in (0,1):
  pic.paste(images[2*k][i],(4+k*400,40))
  draw.text((18+k*400,7),['调整前','调整后'][k],font=font,fill=['#dedede','#95efde'][k])
 if i%4==0:pic.save(d/f'phase-{i}.png')
 frames.append(pic)
frames[0].save(d/'fringe.gif',save_all=True,append_images=frames[1:],duration=175,loop=0,disposal=2)
nearPic=Image.new('RGB',(960,218))
for idx,x in enumerate(runs):
 root=project/'.codex-tmp'/('bridge-room-chain-checks-'+x['run'])
 nearPic.paste(Image.open(root/'lamp-1.png').convert('RGB').crop((350,75,670,293)),(idx*320,0))
nearPic.save(d/'near.png')
for f in ['trace.txt','result.txt','fringe-0-0.png','fringe-0-1.png','lamp-1.png']:shutil.copyfile(out/f,d/f)
for a,b in zip(runs[0]['counts'],runs[2]['counts']):
 assert b[2]>a[2] and b[1]/b[0]<a[1]/a[0]
(d/'evidence.json').write_text(json.dumps(dict(source=parent,runs=runs,restored=len(base),shader=sha(P('Assets/MagicMR/NaturalJellyfish.shader'))),indent=2)+'\n')