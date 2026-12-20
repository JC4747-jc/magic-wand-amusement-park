from pathlib import Path as P
from PIL import Image
import hashlib,json,subprocess,numpy as np
d=P(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
parent='fb7ad844ac888551bfd40dccf8c91f1c62562a6f'
prev=d.parent/'lake-shore-20261221'
assert sha(prev/'evidence.json')=='11d0eaa5ff3e15d92c3704a486659230868d5b75e1bbddc1b5e8847dd32d3d53'
prior=read(prev/'evidence.json')['runs']
e=dict(parent=parent,runs={})
for case,key,tag,group in [('before','room','a','park-room-chain-20261121'),('room','room','c','park-room-chain-20261121'),('bridge','bridge','c','bridge-room-chain-20261122')]:
 run=d.name+'-'+key+'-'+tag
 log=d.parent/group/run
 r=read(log/'resources.json')
 out=P(r['captures']+'-'+run)
 m=d/run/'source-input.json'
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0
 assert sha(m)==r['sourceMetadataSha256'].lower() and sha(P('Tools/run_room_magic_review_bounded.ps1'))==r['launcherSha256'].lower()
 base=prev/(prev.name+'-'+key+'-b')/'source-input.json'
 assert sha(base)==prior[key]['files']['source-input.json']
 expected=read(base)['payloadFiles']
 for a in expected:
  if a['path']=='Assets/Editor/RoomPhotoSceneChecks.cs':
   if case!='before':a['sha256']=sha(P(a['path']))
   else:
    raw=P(a['path']).read_bytes()
    raw=b''.join(line for line in raw.splitlines(keepends=True) if b'Transfer objects survived removal' not in line)
    a['sha256']=hashlib.sha256(raw).hexdigest()
  if a['path']=='Assets/Scripts/MagicMR/RoomPhotoTransfer.cs' and case!='before':
   a['sha256']=sha(P(a['path']))
 assert expected==read(m)['payloadFiles']
 project=P(read(m)['candidateRoot'])
 result=(out/'result.txt').read_text(encoding='utf-8-sig')
 assert result.startswith('PASS:')
 e['runs'][case]=dict(result=result,free=min(v['freeRAMGiB'] for v in r['samples']),files={p.name:sha(p) for p in [m,log/'resources.json',log/'unity.log',*out.iterdir()] if p.is_file()})
 if case=='room':room=out
 if case=='before':before=out
fixture=d.parent/'room-passthrough-20261123-v2/editor-input.json'
assert sha(fixture)==read(m)['replayBinding'].lower()
for a in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-room-chain-fixture'/a['path'])==a['sha256'].lower()
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
import csv
panel=Image.new('RGB',(1080,600))
e['maxEmptyColumns']={}
for j,folder in enumerate([before,room]):
 samples=list(csv.DictReader((folder/'flight.csv').read_text().splitlines()))
 assert len(samples)==75 and all(int(v['count'])==1536 for v in samples[39:70])
 assert samples[-1]['count']=='0' and float(samples[-1]['reveal'])==1
 assert all(float(x['reveal'])<=float(y['reveal']) for x,y in zip(samples,samples[1:]))
 for angle in [0,60]:
  gaps={}
  for tick in [40,44,48,52,56,60,62,64,66,68,70,75]:
   im=Image.open(folder/f'flight-{angle}-{tick}.png').convert('RGB')
   cols=np.where(np.asarray(im)[150:400,100:450].max(axis=(0,2))>32)[0]
   assert len(cols)>3
   gaps[tick]=int((np.diff(cols)-1).max())
   if angle==60 and tick in [60,62,64]:
    panel.paste(im.crop((90,130,450,430)),([60,62,64].index(tick)*360,j*300))
  e['maxEmptyColumns'][f'{j}-{angle}']=gaps
assert e['maxEmptyColumns']['0-60'][62]>100 and e['maxEmptyColumns']['1-60'][62]<5
print(e['maxEmptyColumns'])
panel.save(d/'flight.png')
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
print([v['free'] for v in e['runs'].values()])
