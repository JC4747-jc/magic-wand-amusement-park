from pathlib import Path as P
from PIL import Image
import numpy as np
import json,hashlib,shutil
base=P('Reports/room-surge-20261220')
run=base.name+'-r3'
out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-room-surge-20261220-r3')
log=P('Reports/bridge-room-chain-20261122')/run
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
manifest=base/run/'source-input.json'
src=read(manifest)
inputs={x['path']:x['sha256'] for x in src['payloadFiles']}
prior=read(P('Reports/android-gust-20261220/candidate-input.json'))
changes=[x['path'] for x in prior['payloadFiles'] if inputs[x['path']]!=x['sha256']]
print(changes)
assert len(inputs)==1864 and changes==['Assets/MagicMR/NaturalJellyfish.shader']
changes+=['Assets/Editor/CalibratedRoomMagicChainChecks.cs']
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
  # Unity already blends premultiplied RGB into the transparent target.
  rgb=np.array(im.convert("RGB"),dtype=float)/255
  bg=np.array([12,21,31])/255
  a=np.array(im.getchannel("A"),dtype=float)[:,:,None]/255
  composite=np.minimum(1,rgb**2.2+(1-a)*bg**2.2)**(1/2.2)
  frame.paste(Image.fromarray(np.uint8(composite*255)),(j*336,0))
 frames.append(frame)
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

views={}
sheet=Image.new('RGB',(1020,340))
for i in [-1,0,1]:
 def render(n):return Image.open(out/f'view-{i}-{n}.png').convert('RGBA')
 full=render('full')
 def mask(n):return np.max(np.abs(np.asarray(full,dtype=np.int16)-np.asarray(render(n),dtype=np.int16)),axis=2)>5
 def bbox(a):return Image.fromarray(a).getbbox()
 lamp,lake=mask('no-lamp'),mask('no-lake')
 views[i]=dict(lamp=bbox(lamp),lake=bbox(lake),overlap=int((lamp&lake).sum()),lampPixels=int(lamp.sum()),lakePixels=int(lake.sum()))
 sheet.paste(full.convert('RGB').resize((340,340)),((i+1)*340,0))
sheet.save(base/'views.png')
for v in views.values():
 assert v['overlap']==0 and min(v['lamp'][0],v['lake'][0])>400
 assert v['lampPixels']>3000 and v['lakePixels']>10000
old=out.parent/'bridge-room-chain-checks-room-current-20261219-r3'
history=read(P('Reports/room-current-20261219/evidence.json'))
diff=[]
for n in range(1,9):
 name=f'lamp-entry-{n}.png'
 assert sha(old/name)==history['hashes'][name]
 a,b=[np.asarray(Image.open(x/name).convert('RGBA'),dtype=np.int16) for x in [old,out]]
 diff.append(int((np.max(abs(a-b),axis=2)>5).sum()))
assert max(diff)>10000 and diff[-1]==0
report=dict(views=views,entryDiff=diff,run=run,restored=len(delta),inputs=len(inputs),changed={k:inputs[k] for k in changes},bounds=bounds,minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [manifest,log/'unity.log',log/'resources.json',*out.glob('*.txt'),*out.glob('*.png')]})
(base/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['minFreeGiB'])
