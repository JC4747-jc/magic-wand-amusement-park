from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil,numpy as np
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import subprocess
parent='a204d843a8fd9fb652d53cbd36e5ca64dcd53c2c'
images=[]
runs=[]
for v,num in enumerate([int(__import__("sys").argv[1])],1):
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
    assert sha(P('Assets/Editor/CalibratedRoomMagicChainChecks.cs'))==item['sha256']
    continue
   if item['path']=='Assets/Scripts/Perception/ParkSharedInterface.cs':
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
 assert 'All four effects coexisted;' in trace and 'Explicit stale hand interrupted' in trace
 base=read(d.parent/'android-spell-20261221/before.json')
 assert len(base)==1840 and base=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
 for name in ['result.txt','trace.txt']:shutil.copyfile(out/name,d/('tcp-'+name))
 evidence=dict(parent=parent,run=run,inputs=len(inputs),restored=len(base),angles=angles,free=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',out/'result.txt',out/'trace.txt',P('Assets/Editor/CalibratedRoomMagicChainChecks.cs'),*out.glob('layers-*.png'),*[out/a[1] for a in B+C] ]})
 prev=d.parent/'room-continuity-20261221'
 prior=read(prev/'room-continuity-20261221-r5/source-input.json')['payloadFiles']
 changedFiles=sorted(i['path'] for i in inputs if i not in prior)
 assert changedFiles==['Assets/Editor/CalibratedRoomMagicChainChecks.cs','Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/Perception/ParkSharedInterface.cs'],changedFiles
 rain=[x.split() for x in trace.splitlines() if x.startswith('RainView square-')]
 margins={x.split()[1]:float(x.split()[2]) for x in trace.splitlines() if x.startswith('SquareMargin ')}
 print('rain',rain,'margins',margins)
 assert len(rain)>=6 and len(margins)==len(rain) and min(margins.values())>.01
 assert len(set(x[1] for x in rain))==len(rain) and max(int(x[3]) for x in rain)>=6
 assert all(float(x[2])<float(y[2]) and int(x[4])<=int(y[4]) for x,y in zip(rain,rain[1:]))
 assert int(rain[-1][4])>int(rain[0][4])
 evidence.update(changes=changedFiles,rain=rain,margins=margins)
 for path in [out/'room-main.png',*[out/x[1] for x in rain]]:
  evidence['files'][path.name]=sha(path)
  assert Image.open(path).size==((1024,1024) if path.name=='room-main.png' else (640,640))
 for name in ['room-main.png',rain[0][1],rain[len(rain)//2][1],rain[-1][1]]:shutil.copyfile(out/name,d/name)
 base2=read(d/'r2-tcp.json')
 old=read(d/base2['run']/'source-input.json')['payloadFiles']
 assert len(old)==len(inputs) and [i['path'] for i in inputs if i not in old]==['Assets/Scripts/Perception/ParkSharedInterface.cs','Assets/Editor/CalibratedRoomMagicChainChecks.cs']
 before4=read(d/'r4-tcp.json')
 prior4=read(d/before4['run']/'source-input.json')['payloadFiles']
 assert len(prior4)==len(inputs) and [i['path'] for i in inputs if i not in prior4]==['Assets/Editor/CalibratedRoomMagicChainChecks.cs']
 assert before4['ui']==sha(P('Assets/Scripts/Perception/ParkSharedInterface.cs'))
 assert 'Hand gap ' in trace and 'selected target tracked, lamp cleared' in trace and 'after 3 acknowledged replies' in trace
 evidence['ui']=sha(P('Assets/Scripts/Perception/ParkSharedInterface.cs'))
 def ranges(path):
  img=np.asarray(Image.open(path))
  n=len(img)
  dark=(img[int(n*.453),:n//2,:3]==[21,41,60]).all(1)
  return np.flatnonzero(np.diff(np.r_[False,dark,False])).tolist()
 before=ranges(d/'r2-room-main.png')
 assert sha(d/'r2-room-main.png')==base2['files']['room-main.png'] and before[0]==0
 evidence['columns']={p.name:ranges(p) for p in [out/'room-main.png',*[out/x[1] for x in rain]]}
 print(before,evidence['columns'])
 for name,edges in evidence['columns'].items():
  n=1024 if name=='room-main.png' else 640
  assert len(edges)==6 and edges[0]>.02*n and edges[-1]<.35*n and all(.08*n<b-a<.10*n for a,b in zip(edges[::2],edges[1::2]))
 (d/'tcp.json').write_text(json.dumps(evidence,indent=2)+'\n')
 print(len(B),len(C),angles,evidence['free'])
