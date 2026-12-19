from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=read(d.parent/'android-stars-20261220/candidate-input.json')
sheet=Image.new('RGB',(900,360))
runs=[]
for v in (1,2,3):
 run=d.name+'-r'+str(v)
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
 inputs={x['path']:x['sha256'] for x in m['payloadFiles']}
 assert len(inputs)==1864
 if v==1:
  before=inputs
  assert m['payloadFiles'][:1858]==prior['payloadFiles']
 else:
  assert [k for k in inputs if inputs[k]!=before[k]]==['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs']
 if v==3:
  for k in ['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs','Assets/Editor/CalibratedRoomMagicChainChecks.cs']:assert sha(P(k))==inputs[k]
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
 held=[]
 for a in B:
  if a[3]=='held':
   rgb=np.array(frame(a).crop((430,342,483,380)))
   held.append(int(((rgb.max(axis=2)>80)&(rgb.max(axis=2)-rgb.min(axis=2)>30)).sum()))
 for j,n in enumerate([.74,.9,.97,1.06,1.14,1.23]):
  a=min(B,key=lambda a:abs(float(a[4])-n))
  sheet.paste(frame(a).crop((380,300,530,420)),(150*j,120*(v-1)))
 locked={p.name:sha(p) for p in out.glob('flight-*.png') if int(p.stem[-2:])>=27}
 assert len(locked)==12
 if v==1:reference,first=locked,out
 def image(root,name):return np.array(Image.open(root/name),dtype=np.int16)
 diffs=[]
 for n in range(27,39):
  name=f'flight-{n}.png'
  diff=image(out,name)-image(first,name)
  diffs.append(int((abs(diff)>10).any(2).sum()))
  if n<=33:assert locked[name]==reference[name]
  if 31<=n<=37:
   clear=f'clear-{n}.png'
   diff-=image(out,clear)-image(first,clear)
   assert abs(diff).max()<=10
  if n==38:assert diffs[-1]<30 and B[-1][5]=='0'
 print('raw delta >10',diffs)
 runs.append(dict(run=run,held=held,count=len(rows),free=min(x['freeRAMGiB'] for x in r['samples']),locked=locked,hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',*[out/a[1] for a in rows]]}))
 print(v,held,len(rows),runs[-1]['free'])
sheet.save(d/'comparison.png')
for f in ['trace.txt','result.txt']:shutil.copyfile(out/f,d/f)
frames=[frame(a).crop((300,208,572,448)) for a in rows]
frames[0].save(d/'main.gif',save_all=True,append_images=frames[1:],duration=[150]*len(B)+[100]*(len(C)-1)+[1100],loop=0,disposal=2)
montage=Image.new('RGB',(1088,720))
for i,n in enumerate([3,8,12,14,17,20,23,25,27,33,35,39]):montage.paste(frames[n],(272*(i%4),240*(i//4)))
montage.save(d/'main.png')
(d/'evidence.json').write_text(json.dumps(dict(source='9c4261a6e241130967ffbb68e20386ac40908f8a',runs=runs),indent=2)+'\n')
