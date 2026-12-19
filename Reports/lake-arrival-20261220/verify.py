from pathlib import Path as P
from PIL import Image
import numpy as np,json,hashlib
d=P('Reports/lake-arrival-20261220')
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
evidence=[]
sheet=Image.new('RGB',(880,4*220))
for v in [1,2,3]:
 run=d.name+'-r'+str(v)
 base=d/run
 out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-lake-arrival-20261220-r'+str(v))
 log=P('Reports/bridge-room-chain-20261122')/run
 m=read(base/'source-input.json')
 inputs={f['path']:f['sha256'] for f in m['payloadFiles']}
 assert len(inputs)==1864
 r=read(log/'resources.json')
 assert r['passed'] and not r['guardStop'] and (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 delta=read(base/'staged-delta.json')
 for f in delta:
  p=P(m['candidateRoot'])/f['path']
  assert (sha(p) if p.exists() else None)==f['oldSha256']
 if v==1:before=inputs
 else:
  changed=[k for k in inputs if inputs[k]!=before[k]]
  assert changed==['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs']
  if v==3:
   for k in changed+['Assets/Editor/CalibratedRoomMagicChainChecks.cs']:assert sha(P(k))==inputs[k]
 counts={}
 for j,(name,ref,x,y) in enumerate([('flight','clear',276,168),('side','side-clear',247,175)]):
  counts[name]=[]
  for n in range(31,38):
   def im(s):return Image.open(out/f'{s}-{n}.png').convert('RGB')
   full,clear=im(name),im(ref)
   visible=np.max(np.asarray(clear),axis=2)>0
   affected=np.max(abs(np.asarray(full,dtype=np.int16)-np.asarray(clear,dtype=np.int16)),axis=2)>10
   roi=np.s_[y:y+55,x:x+26]
   counts[name].append([int(visible[roi].sum()),int((affected&visible)[roi].sum()),int(affected.sum())])
   if v!=2 and 32<=n<=35:
    sheet.paste(full.crop((x-97,y-85,x+123,y+135)),((n-32)*220,(2*j+v//3)*220))
 print(v,{k:sum(x[1] for x in a) for k,a in counts.items()})
 evidence.append(dict(run=run,counts=counts,restored=len(delta),free=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [base/'source-input.json',log/'resources.json',log/'unity.log',*out.glob('*.txt'),*out.glob('*flight*.png'),*out.glob('side*.png'),*out.glob('clear*.png')]}))
sheet.save(d/'comparison.png')

print([e['free'] for e in evidence])
for key in counts:
 old=evidence[0]['counts'][key]
 new=counts[key]
 assert sum(x[1] for x in new)<sum(x[1] for x in old)
 assert new[-1][2]==0 and all(x[2]>0 for x in new[:5])
for e in evidence:
 for i in range(1,31):
  key=f'flight-{i:02}.png'
  assert e['hashes'][key]==evidence[0]['hashes'][key],key
(d/'evidence.json').write_text(json.dumps(dict(changed={p:inputs[p] for p in changed+['Assets/Editor/CalibratedRoomMagicChainChecks.cs']},runs=evidence),indent=2)+'\n')
frames=[]
for n in range(18,39):
 im=Image.open(out/f'flight-{n:02}.png').convert('RGB')
 frames.append(im.crop((112,42,512,402)))
frames[0].save(d/'release.gif',save_all=True,append_images=frames[1:],duration=[110]*20+[880],loop=0)

