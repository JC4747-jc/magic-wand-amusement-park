from pathlib import Path
import hashlib,json,subprocess,sys,shutil,csv
from PIL import Image
d=Path(__file__).resolve().parent
base=d.parent/'android-aurora-20261221'
project=Path('D:/MagicMRSourceCandidate/20261120')
run=d.name+'-willow-r'+sys.argv[1]
out=project/'.codex-tmp'/('miti360-hci-willow-'+run)
lab=d/run
parent='e31edf7694d74225141215df7f4b2251f2f6d864'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def blob(p):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+p])).hexdigest()
meta=read(lab/'service-resources.json')
g=d.parent/'public-tree-miti360-hci-20261122'
guard=read(g/run/'resources.json')
assert guard['passed'] and not guard['guardStop'] and guard['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert meta['nativeExit']==0 and not meta['guardStops'] and meta['sourceBase']==parent and sha(lab/'service.log')==meta['serviceLogSha256']
assert meta['serviceStartGiB']>=5 and meta['editorStartGiB']>=6
assert sha(g/'isolated-profiles.json')==meta['inputs']['tree-config']
cfg=read(g/'isolated-profiles.json')['tree']
assert cfg['validation']=='PUBLIC_MITI360_TREE_RESEARCH_ONLY' and sha(Path(cfg['weights']))==meta['inputs']['tree.pt']
assert json.loads(subprocess.check_output(['git','show',parent+':object-detection-demo/scene_profiles.json']))['tree']['weights'] is None
for k,v in meta['inputs'].items():
 if k in ['tree-config','tree.pt']:continue
 if k.startswith('000'):assert sha(d.parent/'public-tree-miti360-pilot-20261122'/k)==v
 else:assert blob('object-detection-demo/'+k)==v
assert sha(g/'staging-season-willow/fixture.json')==read(lab/'source-input.json')['replayBinding'].lower()
subprocess.run([sys.executable,base/'verify_inputs.py',read(base/'candidate-input.json')['gitHead']],check=True,stdout=subprocess.PIPE)
def mapping(p,count):
 rows=read(p)['payloadFiles']
 m={x['path']:x['sha256'] for x in rows}
 assert len(m)==len(rows)==count
 return m
expected=mapping(base/'candidate-input.json',1860)
tree='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
assert subprocess.check_output(['git','diff','--name-only',read(base/'candidate-input.json')['gitHead'],parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines()==[tree]
shader='Assets/MagicMR/NaturalTreeLeaves.shader'
expected[tree]=sha(Path(tree))
expected[shader]=sha(Path(shader))
expected['Assets/Editor/HciSeasonTreeChecks.cs']=sha(d/'willow.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs']=sha(d/'TreeLive.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs.meta']=sha(d.parent/'gust-20261218/Miti360TreeHciReplay.cs.meta')
expected['Assets/Scripts/MagicMR/ParkController.cs']=sha(Path('Assets/Scripts/MagicMR/ParkController.cs'))
assert expected['Assets/Scripts/MagicMR/ParkController.cs']=='0a7ec969d9aa2b3fe9694a2e5a30d3e61caf16aac3ef3a8e835cdf916594d104'
assert expected==mapping(lab/'source-input.json',1862)
before=read(base/'before.json')
assert len(before)==1840 and before=={p.relative_to(project).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (project/folder).rglob('*') if p.is_file()}
rows=[json.loads(x) for x in (out/'live.jsonl').read_text().splitlines()]
assert (out/'result.txt').read_text().startswith('PASS:') and len(rows)>100
ids=set()
for i,row in enumerate(rows):
 assert row['scene']=='tree' and row['status']=='OK' and row['weights_sha256']==meta['inputs']['tree.pt']
 assert row['frame_id']==i+2 and (i==0 or row['timestamp']>rows[i-1]['timestamp'])
 if row['detections']:
  item,=[x for x in row['detections'] if x['class_name']=='Tree' and x['confidence']>=.5]
  ids.add(item['instance_id'])
assert len(ids)==1
trace=(out/'public-picf-chain.txt').read_text()
assert trace.count('selected='+next(iter(ids))+' from=productionPointPinch')==2
loss=[x['frame_id'] for x in rows if not x['detections']]
assert len(loss)==2 and loss[0]==6 and loss[1]>20
for i in range(4):
 line,=[l for l in trace.splitlines() if l.startswith('frame='+str(loss[-1]+i)+' ')]
 assert line.endswith('tracked='+str(i==3))
 if not i:assert 'NO_TARGET' in line
angles=(out/'loss.tsv').read_text().splitlines()
assert float(angles[0].split()[1])>2 and float(angles[-1].split()[1])<.1
files=['result.txt','public-picf-chain.txt','loss.tsv','willow-motion.txt','focus.txt','gesture-timing.txt','selection-checks.txt']
images=['main-lash-before-loss','main-lash-hidden','main-lash-recovered','02-lash','02-lash-motion','04-scar-detail','05-sealed','07-treasure-detail']
canvas=Image.new('RGB',(1200,600))
for i,n in enumerate(images):
 im=Image.open(out/(n+'.png')).convert('RGB')
 im.thumbnail((300,300))
 canvas.paste(im,(300*(i%4),300*(i//4)))
canvas.save(d/'sequence.png')
for n in files:shutil.copyfile(out/n,d/n)
report=dict(parent=parent,inputs=meta['inputs'],researchOnly=True,selected=sorted(ids),responses=len(rows),missFrames=loss,restored=len(before),tested=len(expected),minSampleGiB=min(s['freeRAMGiB'] for s in meta['samples']+guard['samples']),proof={p.name:sha(p) for p in [lab/'service-resources.json',lab/'source-input.json',g/run/'resources.json',g/run/'unity.log',out/'live.jsonl',out/'synthetic-events.csv',*[out/(n+'.png') for n in images]]})
probes=[json.loads(l) for l in (out/'pairs.jsonl').read_text().splitlines()]
table=list(csv.DictReader((out/'pairs.tsv').read_text().splitlines(),delimiter='\t'))
ref=read(d.parent/'public-tree-miti360-pilot-20261122/result.json')['observations']
for key in ['intrinsics','baselineMetres']:
 assert ref[1][key]==ref[7][key]
assert len(probes)==6 and len(table)==15
prev=rows[-1]
for i,r in enumerate(probes):
 assert r['frame_id']==prev['frame_id']+1 and r['timestamp']>prev['timestamp']
 assert r['weights_sha256']==meta['inputs']['tree.pt'] and r['status']=='OK' and r['scene']=='tree'
 ds=r['detections']
 group=[a for a in table if int(a['frame'])==r['frame_id']]
 far=i<3
 assert len(group)==len(ds)==len(set(b['instance_id'] for b in ds))==(2 if far else 3)
 for a,b in zip(group,ds):
  assert a['folder']==('000008' if far else '000002') and a['id']==b['instance_id'] and b['class_name']=='Tree'
  assert abs(float(a['score'])-b['confidence'])<.0001 and int(a['x'])==round(b['centerX']) and int(a['y'])==round(b['centerY'])
  assert a['selectable']==str(i==5) and a['tracked']==(next(iter(ids)) if i==5 else '')
  if far:
   assert b['confidence']>=.5 and a['status'].startswith('DEPTH_UNRELIABLE')
   assert (a['gate']=='Only 1/9 textured matches' if int(a['x'])<200 else a['gate']=='too few consistent stereo patches' and float(a['depth'])>3)
  elif b['confidence']>=.5:
   assert a['gate']=='OK' and a['id'] in ids and abs(float(a['depth'])-1.66)<.01
  else:assert a['gate']=='low score'
 prev=r
 r.pop('weights')
shutil.copyfile(out/'pairs.tsv',d/'pairs.tsv')
(d/'pairs.json').write_text(json.dumps(probes,indent=2)+'\n')
report['proof']['pairs.jsonl']=sha(out/'pairs.jsonl')
report['probeFrames']=[r['frame_id'] for r in probes]
pc='Assets/Scripts/MagicMR/ParkController.cs'
for path,name,retained in [(out,'reselection',False)]:
 seq=[json.loads(x) for x in (path/'jump.jsonl').read_text().splitlines()]
 vals=list(csv.DictReader((path/'jump.tsv').read_text().splitlines()[:5],delimiter='\t'))
 previous=json.loads((path/'pairs.jsonl').read_text().splitlines()[-1])
 assert len(vals)==len(seq)==4
 for j,(a,b) in enumerate(zip(vals,seq)):
  assert b['frame_id']==int(a['frame'])==previous['frame_id']+1 and b['timestamp']>previous['timestamp']
  assert b['weights_sha256']==meta['inputs']['tree.pt'] and b['detections']==previous['detections']
  assert float(a['offset'])==(0 if j else .6) and float(a['shift'])<.01 and a['tracked']==str(j==3)
  assert a['selected']==str(retained) and a['selectable']==str(retained and j==3)
  previous=b
 shutil.copyfile(path/'jump.tsv',d/(name+'.tsv'))
 report['proof'][name+'-jump.jsonl']=sha(path/'jump.jsonl')
assert 'neighbor then original\tPASS' in (out/'jump.tsv').read_text()
report['changes']={p:expected[p] for p in ["Assets/Scripts/Perception/ParkStereoReceiver.cs","Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs"]}
assert report['changes']==read(d.parent/'tree-stereo-support-20261221/picf-960.json')['changes']
timing=out/'timing.csv'
frames=list(csv.reader(timing.read_text().splitlines()))
assert len(frames)>10 and float(frames[0][1])==0 and float(frames[-1][1])>=1.2
assert all(r[7:]==['1','True'] for r in frames)
for a,b in zip(frames,frames[1:]):
 assert int(b[0])==int(a[0])+1 and float(b[1])>float(a[1])
 assert all(float(b[j])+1e-5>=float(a[j]) for j in [4,5,6])
def first(k,minimum):
 return next(float(r[1]) for r in frames if float(r[k])>=minimum)
on=next(i for i,r in enumerate(frames) if r[3]=='True')
assert all(r[3]=='True' for r in frames[on:])
opened=first(4,104.999)
back=first(6,.01201)
front=first(5,.01201)
end=first(5,.070999)
assert float(frames[-1][6])>=.100999 and back<front<=end
assert any(.0121<float(r[5])<.0709 for r in frames)
# Pump records before Update. Integrate the preceding frame's unscaled dt.
def smooth(x):
 x=min(1,max(0,x))
 return x*x*(3-2*x)
# Reward becomes active during the preceding player frame.
progress=float(frames[on-1][2])/.65
errors=[]
for prev,row in zip(frames[on:],frames[on+1:]):
 progress=min(1,progress+float(prev[2])/.65)
 errors.append([abs(float(row[4])-105*smooth(progress)),abs(float(row[5])-(.012+.059*smooth((progress-.57)/.43))),abs(float(row[6])-(.012+.089*smooth((progress-.5)/.44)))])
maxError=list(map(max,zip(*errors)))
print(maxError)
assert maxError[0]<.1 and max(maxError[1:])<.0001
assert abs(float(frames[on][1])-.3)<.06 and abs(end-float(frames[on][1])-.65)<.04
report['reward']=dict(maxError=maxError,visible=float(frames[on][1]),back=back,front=front,lid=opened,end=end,frames=len(frames),maxFrameGap=max(float(r[2]) for r in frames[on+1:] if float(r[1])<=end),csv=sha(timing),tree=expected[tree])
print(report['reward'])
shutil.copyfile(timing,d/timing.name)
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(rows),loss,report['minSampleGiB'])

