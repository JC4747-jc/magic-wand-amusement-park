from pathlib import Path
import hashlib,json,subprocess,sys,shutil,csv
from PIL import Image
d=Path(__file__).resolve().parent
base=d.parent/'android-treetrack-20261221'
project=Path('D:/MagicMRSourceCandidate/20261120')
run=d.name+'-willow-r'+sys.argv[1]
out=project/'.codex-tmp'/('miti360-hci-willow-'+run)
lab=d/run
parent='4a6e98a10e50c2c13f3c5d2ead9c6ef5067bd1f4'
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
revision=read(base/'candidate-input.json')['gitHead']
assert set(subprocess.check_output(['git','diff','--name-only',revision,parent,'--','Assets','Packages','ProjectSettings']).decode().splitlines())=={'Assets/Scripts/MagicMR/ParkController.cs','Assets/Scripts/Perception/ParkStereoReceiver.cs'}
subprocess.run([sys.executable,base/'verify_inputs.py',revision],check=True,stdout=subprocess.PIPE)
def mapping(p,count):
 rows=read(p)['payloadFiles']
 m={x['path']:x['sha256'] for x in rows}
 assert len(m)==len(rows)==count
 return m
expected=mapping(base/'candidate-input.json',1860)
expected['Assets/Editor/HciSeasonTreeChecks.cs']=sha(d/'willow.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs']=sha(d/'TreeLive.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs.meta']=sha(d.parent/'gust-20261218/Miti360TreeHciReplay.cs.meta')
pc='Assets/Scripts/MagicMR/ParkController.cs'
pr='Assets/Scripts/Perception/ParkStereoReceiver.cs'
tree='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
assert expected[tree]==blob(tree)!=sha(Path(tree))
for f in [pc,pr,tree]:
 if f!=tree: assert sha(Path(f))==blob(f)
 expected[f]=sha(Path(f))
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
initial=read(d/(d.name+'-willow-r'+sys.argv[2])/'source-input.json')
baseline=project/'.codex-tmp'/('miti360-hci-willow-'+d.name+'-willow-r'+sys.argv[2])
oldTest=(d/'baseline.cs.txt').read_bytes()
assert mapping(d/(d.name+'-willow-r'+sys.argv[2])/'source-input.json',1862)=={**expected,tree:blob(tree),'Assets/Editor/HciSeasonTreeChecks.cs':hashlib.sha256(oldTest).hexdigest()}
prior=read(d/(d.name+'-willow-r'+sys.argv[2])/'service-resources.json')
assert prior['inputs']==meta['inputs'] and not prior['guardStops'] and prior['nativeExit']==0
assert (baseline/'result.txt').read_text().startswith('PASS:')
for path,name,retained in [(baseline,'before',False),(out,'after',False)]:
 previous=json.loads((path/'pairs.jsonl').read_text().splitlines()[-1])
 frames=[json.loads(x) for x in (path/'transient.jsonl').read_text().splitlines()]
 data=list(csv.DictReader((path/'transient.tsv').read_text().splitlines(),delimiter='\t'))
 assert len(data)==len(frames)==10
 assert [float(a['offset']) for a in data]==[.28,0,.28,-.28,0,.28,.28,0,0]+[0]
 for i,(a,b) in enumerate(zip(data,frames)):
  assert b['frame_id']==int(a['frame'])==previous['frame_id']+1 and b['timestamp']>previous['timestamp']
  assert b['weights_sha256']==meta['inputs']['tree.pt'] and b['detections']==previous['detections']
  assert a['tracked']==a['selected']==a['selectable']=='True'
  assert abs(float(a['age'])-(.24 if i in (0,2,3,5,7) else 0))<.001
  assert abs(float(a['shift'])-([0,0,0,0,0,0,.266,.266,.013,.001])[i])<.003
  previous=b
 shutil.copyfile(path/'transient.tsv',d/(name+'.tsv'))
 report['proof'][name+'-transient.jsonl']=sha(path/'transient.jsonl')
 report[name+'ShiftsMetres']=[float(a['shift']) for a in data]

 seq=[json.loads(x) for x in (path/'jump.jsonl').read_text().splitlines()]
 vals=list(csv.DictReader((path/'jump.tsv').read_text().splitlines()[:5],delimiter='\t'))

 assert len(vals)==len(seq)==4
 for j,(a,b) in enumerate(zip(vals,seq)):
  assert b['frame_id']==int(a['frame'])==previous['frame_id']+1 and b['timestamp']>previous['timestamp']
  assert b['weights_sha256']==meta['inputs']['tree.pt'] and b['detections']==previous['detections']
  assert float(a['offset'])==(0 if j else .6) and float(a['shift'])<.01 and a['tracked']==str(j==3)
  assert a['selected']==str(retained) and a['selectable']==str(retained and j==3)
  previous=b
 shutil.copyfile(path/'jump.tsv',d/(name+'-jump.tsv'))
 report['proof'][name+'-jump.jsonl']=sha(path/'jump.jsonl')

 packets=[json.loads(x) for x in (path/'identity-source.jsonl').read_text().splitlines()]
 records=list(csv.DictReader((path/'identity.tsv').read_text().splitlines(),delimiter='\t'))
 assert len(packets)==len(records)==14
 assert [a['ids'] for a in records]==['A','B','A','A','A','A','AAB','A','A','A','AB','BA','A','']
 assert [float(a['offset']) for a in records]==[.28,.32,.28,0,0,0,.28,0,0,0,.16,.16,0,0]
 for i,(a,b) in enumerate(zip(records,packets)):
  assert b['frame_id']==int(a['frame'])==previous['frame_id']+1 and b['timestamp']>previous['timestamp']
  assert b['weights_sha256']==meta['inputs']['tree.pt'] and b['detections']==previous['detections']
  assert a['trackedA']==a['trackedB']==str(i<13) and a['selectedA']=='True'
  assert a['pendingA']==str(i in [0,2,10,12])
  assert a['pendingB']==str(i==10)
  x=([0]*11+[.152]*3)[i]
  y=.32 if i<6 else .282 if i<11 else .166
  assert abs(float(a['A'])-x)<.002 and abs(float(a['B'])-y)<.002

  previous=b
 report['proof'][name+'-identity-source.jsonl']=sha(path/'identity-source.jsonl')
 shutil.copyfile(path/'identity.tsv',d/(name+'-identity.tsv'))
assert 'neighbor then original\tPASS' in (out/'jump.tsv').read_text()
report['syntheticIdentityProbe']='Generated IDs and repeated boxes from a single detection, synthetic capture poses, 240 ms observation age. Not a field two-tree test.'
report['tree']={'before':blob(tree),'after':sha(Path(tree))}
report['receiver']={'before':blob(pr),'after':sha(Path(pr))}
report['controller']={'before':blob(pc),'after':sha(Path(pc))}
report['baselineInputs']=sha(d/(d.name+'-willow-r'+sys.argv[2])/'source-input.json')
import numpy as np
sheet=Image.new('RGB',(1200,600))
for row,(path,label) in enumerate([(baseline,'before'),(out,'after')]):
 marks=list(csv.DictReader((path/'mark.tsv').read_text().splitlines(),delimiter='\t'))
 assert len(marks)==6 and all(int(a['points'])==26 for a in marks)
 shutil.copyfile(path/'mark.tsv',d/(label+'-mark.tsv'))
 report[label+'Marks']=[]
 for col,suffix in enumerate(['0','1','2','whole']):
  f=path/('mark-'+suffix+'.png' if col<3 else 'whole.png')
  off=path/('bare-'+suffix+'.png')
  im=Image.open(f).convert('RGB')
  assert im.size==(800,800)
  bare=np.asarray(Image.open(off).convert('RGB'),dtype=int)
  diff=np.max(np.abs(np.asarray(im,dtype=int)-bare),axis=2)>12
  y,x=np.where(diff)
  edge=int(((x<4)|(y<4)|(x>=796)|(y>=796)).sum())
  core=int(diff[324:476,350:450].sum())
  stat=dict(phase=suffix,changed=len(x),edge=edge,core=core,on=sha(f),off=sha(off))
  assert len(x)>0
  if col<3:
   stat['rotationalOverlap']=float((diff & diff[::-1,::-1]).sum()/len(x))
   if row:
    assert edge==core==0 and stat['rotationalOverlap']>.95 and 5000<len(x)<35000
   else:assert edge>0
  elif row:assert 40<len(x)<report['beforeMarks'][3]['changed']/5
  print(label,suffix,len(x),edge,core)
  report[label+'Marks'].append(stat)
  if col==3:im=im.crop((250,420,550,720))
  sheet.paste(im.resize((300,300),Image.Resampling.LANCZOS),(300*col,300*row))
sheet.save(d/'comparison.png')
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(rows),loss,report['minSampleGiB'])

