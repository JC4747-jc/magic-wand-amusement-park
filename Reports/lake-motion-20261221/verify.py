from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/lake-motion-20261221')
mode=sys.argv[1]
assert mode=='room'
plant=mode=='plant'
a=P('Reports/android-anchor-20261221')
run=d.name+'-'+mode+('-'+sys.argv[2])
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-plant-live-20261123' if plant else 'Reports/bridge-room-chain-20261122')/run
parent='2ea9bfb880c8b5acd25ccc225d757b32c4019185'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
src=read(r/'source-input.json')
binding=d.parent/('bridge-live-plant-20261123-v2' if plant else 'room-passthrough-20261123-v2')/'editor-input.json'
assert sha(binding)==src['replayBinding'].lower()
for f in read(binding)['fixtureFiles']:
 assert sha(project/'.codex-tmp'/('park-'+mode+'-chain-fixture')/f['path'])==f['sha256'].lower()
rows=src['payloadFiles']
assert len(rows)==1864 and len({x['path'] for x in rows})==1864
expected=rows[:1858]
assert [x['path'] for x in expected]==[x['path'] for x in read(a/'candidate-input.json')['payloadFiles']]
shader='Assets/MagicMR/NaturalJellyfish.shader'
edit='Assets/Scripts/MagicMR/PointFlowerMorph.cs'
assert sha(P(edit))=='94ba75f2f89e9107cc61fbf51ab96461f78ad306cae8beded63773e21290f38b'
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
  if x['path']==edit:
   assert x['sha256']==sha(P(edit))
   continue
  proc.stdin.write((parent+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
test='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
body=P(test).read_bytes()
tested=hashlib.sha256(body).hexdigest()
assert all((tested if x['path']==test else blob(x['path']))==x['sha256'] for x in rows[1858:])
original=read(a/'candidate-input.json')['payloadFiles']
assert [x['path'] for x,y in zip(expected,original) if x!=y]==[edit]
assert sha(P(edit))==blob(edit)
apk=read(a/'acceptance.json')
assert apk['source']=='81e82c4f9853484d54c46bc161a925d43b1935ea' and sha(a/'candidate-input.json')==apk['proof']['candidate-input.json']
assert tested=='f22030df1ace238ef900cc9c10fef996a9ad96fd466c0d9eb96ca4f0e88d1d34' and tested==blob(test)
assert sha(a/(a.name+'-r14/AllScenesValidation.apk'))==apk['sha256']
base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
out=project/'.codex-tmp'/('bridge-room-chain-checks-'+run)
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
assert res['launcherSha256']==sha(P('Tools/run_room_magic_review_bounded.ps1'))
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS: saved BridgeStereoFusion acknowledged Room')
from PIL import Image
import numpy as np
def get(n):return np.asarray(Image.open(out/(n+'.png')).convert('RGBA')).astype(np.int16)
def count(im):return int((im[:,:,3]>127).sum())
def margins(im):
 y,x=np.where(im[:,:,3]>0)
 return int(min(x.min(),im.shape[1]-1-x.max(),y.min(),im.shape[0]-1-y.max()))
stages=[get('ripple-open-'+str(i)) for i in [12,25,37,50,62,75,87,100]]
motion=[get(f'ripple-{i}') for i in range(4)]
def stats(delta):
 return [float(delta.mean()),int(delta.max()),int((delta>8).sum())]
def regions(a,b):
 diff=np.abs(a[:,:,:3]-b[:,:,:3])
 return {k:stats(diff[y:Y,x:X]) for k,x,X,y,Y in [('sky',352,608,135,254),('mountains',320,620,295,354),('far',322,406,368,404),('near',449,635,358,441),('water',324,625,485,600)]}
counts=[count(v) for v in stages]

def increasing(series):
 assert all(a<b for a,b in zip(series,series[1:]))
 return series
increasing(counts)
assert min(map(margins,stages+motion))>=32
phase=regions(motion[0],motion[1])
assert phase['water'][0]>5 and max(phase[k][1] for k in ('far','near','mountains','sky'))<=2
seam=stats(abs(motion[0]-motion[3]))
assert seam[1]<=1
clip=[f'ripple-clip-{i:02}' for i in range(36)]
flight=[f'flight-{i:02}' for i in range(1,39)]
assert min(margins(get(n)) for n in flight+clip)>=16
masks={side:increasing([count(get(f'{side}clear-{i}')) for i in range(31,38)]) for side in ('','side-')}
clips=[get(n) for n in clip]
rois={}
for name,x,X,y,Y in [('far',161,203,184,202),('near',225,317,179,220),('water',162,310,243,300),('mountains',161,310,145,177)]:
 roi=np.array([c[y:Y,x:X,:3] for c in clips])
 spread=stats(np.ptp(roi,axis=0))
 least=float(np.min(np.abs(np.diff(roi,axis=0)).mean((1,2,3))))
 assert (least>.5 if name=='water' else spread[1]<=2)
 rois[name]=dict(rangeStats=spread,minMeanChange=least)
# APNG lossless encoding. Confirm every decoded pixel against the Unity frames.
def encode(names,rate,filename):
 images=[Image.open(out/(n+'.png')).convert('RGBA') for n in names]
 path=d/filename
 images[0].save(path,format='PNG',save_all=True,append_images=images[1:],duration=[round((i+1)*1000/rate)-round(i*1000/rate) for i in range(len(names))],loop=0,disposal=0,blend=0)
 with Image.open(path) as encoded:
  t=0
  for i in range(encoded.n_frames):
   encoded.seek(i)
   start=round(t*rate/1000)
   t+=encoded.info['duration']
   for frame in range(start,round(t*rate/1000)):
    assert encoded.convert('RGBA').tobytes()==images[frame].tobytes()
  assert abs(t-len(names)*1000/rate)<1
  print(filename,path.stat().st_size,encoded.n_frames,t)
 return sha(path)
outputs={n:encode(seq,rate,n) for seq,rate,n in [(flight,20,'flight.apng'),(clip,12,'water.apng')]}
for name in ['result.txt','trace.txt','flight-32.png','side-34.png','ripple-0.png']:
 shutil.copyfile(out/name,d/name)
files={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',r/'source-input.json',out/'trace.txt',out/'result.txt',*sorted(out.glob('*.png'))]}
data=dict(source=parent,scope=res['scope'],files=files,outputs=outputs,fixture=src['replayBinding'],inputCount=len(rows),restored=len(base),minRAM=min(x['freeRAMGiB'] for x in res['samples']),launcher=res['launcherSha256'],openPixels=counts,clearPixels=masks,phase=phase,seam=seam,clip=rois)
(d/'checks.json').write_text(json.dumps(data,indent=2))
print(data['minRAM'],len(files))