from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil
base=P('Reports/room-current-20261219')
run=base.name+'-r3'
out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-room-current-20261219-r3')
log=P('Reports/bridge-room-chain-20261122')/run
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
manifest=base/run/'source-input.json'
src=read(manifest)
inputs={x['path']:x['sha256'] for x in src['payloadFiles']}
prior=read(P('Reports/room-view-20261218/room-view-20261218-v5/source-input.json'))
changes=[x['path'] for x in prior['payloadFiles'] if inputs[x['path']]!=x['sha256']]
print(changes)
assert len(inputs)==1860 and len(changes)==6
for k in changes:assert sha(P(k))==inputs[k]
delta=read(base/run/'staged-delta.json')
for f in delta:
 p=P(src['candidateRoot'])/f['path']
 assert (sha(p) if p.exists() else None)==f['oldSha256']
r=read(log/'resources.json')
assert r['passed'] and not r['guardStop'] and (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
bounds={}
frames=[]
for i,v in enumerate([12,25,37,50,62,75,87,100]):
 frame=Image.new('RGB',(672,448),(12,21,31))
 for j,n in enumerate([f'ripple-open-{v}',f'lamp-entry-{i+1}']):
  im=Image.open(out/(n+'.png')).convert('RGBA')
  a=im.getchannel('A')
  b=a.getbbox()
  bounds[n]=b
  assert b[0]>180 and b[2]<780 and b[1]>0 and b[3]<800,b
  im=im.crop((180,0,780,800)).resize((336,448),Image.Resampling.LANCZOS)
  frame.paste(im,(j*336,0),im)
 frames.append(frame)
print(bounds)
assert all(a[1]>b[1] for a,b in zip(list(bounds.values())[1::2],list(bounds.values())[3::2]))
for n in ['room-main.png','recognized-room-effects.png','trace.txt','result.txt']:shutil.copyfile(out/n,base/n)
frames[0].save(base/'entry.gif',save_all=True,append_images=frames[1:],duration=[155]*7+[1100],loop=0)
sheet=Image.new('RGB',(1008,448))
for i in range(3):
 fr=frames[1+3*i].resize((336,224))
 sheet.paste(fr,(i*336,0))
for i,n in enumerate(['room-main.png','recognized-room-effects.png']):
 im=Image.open(base/n);im.thumbnail((490,224));sheet.paste(im,(i*500+90,224))
sheet.save(base/'preview.png')
report=dict(run=run,restored=len(delta),inputs=len(inputs),changed={k:inputs[k] for k in changes},bounds=bounds,minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [manifest,log/'unity.log',log/'resources.json',*out.glob('*.txt'),*out.glob('*.png')]})
(base/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['minFreeGiB'])
