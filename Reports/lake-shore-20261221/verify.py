from pathlib import Path as P
from PIL import Image
import hashlib,json,subprocess,numpy as np
d=P(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
parent='75a3ef5d8419ff2af405d13d1ae1bace737b818e'
prev=d.parent/'scene-map-20261220'
assert sha(prev/'evidence.json')=='4e5b7fc43df3ffac2e728e39f5c3708084fd387e9d19edaa999c74242e3e90da'
prior=read(prev/'evidence.json')['runs']
shader=P('Assets/Resources/MagicMR/SwanLakeWindow.shader')
e=dict(parent=parent,shader=sha(shader),runs={})
for case,group,old,key in [('room','room-effect-review-20261120','RoomMagic-v5','RoomMagic'),('bridge','bridge-room-chain-20261122','bridge','BridgeRoom')]:
 run=d.name+'-'+case+'-b'
 log=d.parent/group/run
 r=read(log/'resources.json')
 out=P(r['captures']+'-'+run)
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0
 assert sha(m)==r['sourceMetadataSha256'].lower() and sha(P('Tools/run_room_magic_review_bounded.ps1'))==r['launcherSha256'].lower()
 base=prev/(prev.name+'-'+old)/'source-input.json'
 assert sha(base)==prior[key]['files']['source-input.json']
 expected=read(base)['payloadFiles']
 for a in expected:
  if a['path']==shader.as_posix():a['sha256']=sha(shader)
  elif a['path'] in ['Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs']:
   a['sha256']=hashlib.sha256(subprocess.check_output(['git','show',parent+':'+a['path']])).hexdigest()
 assert expected==read(m)['payloadFiles']
 project=P(read(m)['candidateRoot'])
 result=(out/'result.txt').read_text(encoding='utf-8-sig')
 assert result.startswith('PASS:')
 e['runs'][case]=dict(result=result,free=min(v['freeRAMGiB'] for v in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 if case=='room':room=out
fixture=d.parent/'room-passthrough-20261123-v2/editor-input.json'
assert sha(fixture)==read(m)['replayBinding'].lower()
for a in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-room-chain-fixture'/a['path'])==a['sha256'].lower()
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
old=project/'.codex-tmp/hci-room-magic-scene-map-20261220-RoomMagic-v5/02-window-detail-a.png'
assert sha(old)==prior['RoomMagic']['files'][old.name]
images=[Image.open(f).convert('RGB') for f in [old,room/old.name,room/'02-window-detail-b.png']]
panel=Image.new('RGB',(960,720))
for i,im in enumerate(images[:2]):panel.paste(im.crop((240,40,720,760)),(480*i,0))
panel.save(d/'shore.png')
def mask(im):
 a=np.asarray(im)
 return (a!=a[0,0]).any(axis=2)
a,b,c=map(mask,images)
assert np.array_equal(a[:520],b[:520]) and np.array_equal(b[:520],c[:520])
assert not b[:30].any() and not b[-30:].any()
e['shore']=dict(old=int(a[570:].sum()),new=int(b[570:].sum()),changed=int((b[570:]!=c[570:]).sum()))
assert e['shore']['old']>e['shore']['new']>0 and e['shore']['changed']>500
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert 'corner alpha=0.0000' in trace and 'selected target tracked, lamp cleared' in trace and 'interrupted the second transfer and cleared particles' in trace
for action in ['Appearance','Agency','Rule','Deconstruction']:assert 'Accepted '+action+' once' in trace
B,C=([v.split() for v in trace.splitlines() if v.startswith('View view-'+k+'-')] for k in ['2','3'])
assert len(B)==28 and len(C)==20 and all(float(x[6])==1 for x in C) and float(C[-1][7])==1
assert all(float(x[6])<=float(y[6]) for x,y in zip(B,B[1:]))
for stage in ['gather','held','release']:assert any(x[3]==stage and x[5]=='1536' for x in B)
shots=Image.new('RGB',(1200,520))
for i,v in enumerate([min(B,key=lambda v:abs(float(v[4])-t)) for t in [.14,.48,.9,1.32,1.64,1.72]]+[C[1],C[-1]]):
 shots.paste(Image.open(out/v[1]).convert('RGB').crop((270,180,570,440)),(300*(i%4),260*(i//4)))
shots.save(d/'transfer.png')
(d/'trace.txt').write_bytes((out/'trace.txt').read_bytes())
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
print(e['shore'],[v['free'] for v in e['runs'].values()])
