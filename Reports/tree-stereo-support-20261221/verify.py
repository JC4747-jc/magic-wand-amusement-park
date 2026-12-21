from pathlib import Path
import hashlib,json,subprocess,sys,shutil,csv
import statistics
d=Path(__file__).resolve().parent
base=d.parent/'android-tree-jump-20261221'
project=Path('D:/MagicMRSourceCandidate/20261120')
run=d.name+'-willow-r'+sys.argv[1]
out=project/'.codex-tmp'/('miti360-hci-willow-'+run)
lab=d/run
parent='186a4524c5ecf0c65a15ab32f1c6770105cc2556'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def blob(p):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+p])).hexdigest()
meta=read(lab/'service-resources.json')
g=d.parent/'public-tree-miti360-hci-20261122'
guard=read(g/run/'resources.json')
assert guard['passed'] and not guard['guardStop'] and guard['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert meta['nativeExit']==0 and not meta['guardStops'] and meta['sourceBase']==parent and sha(lab/'service.log')==meta['serviceLogSha256']
assert meta['serviceStartGiB']>=5 and meta['editorStartGiB']>=6
assert sha(Path('D:/MagicMRSourceCandidate/plant-main-live-20261218')/(run+'.json'))==meta['inputs']['tree-config']
cfg=read(Path('D:/MagicMRSourceCandidate/plant-main-live-20261218')/(run+'.json'))['tree']
assert cfg['validation']=='MITI_SCALE_RESEARCH_ONLY' and sha(Path(cfg['weights']))==meta['inputs']['tree.pt']
assert json.loads(subprocess.check_output(['git','show',parent+':object-detection-demo/scene_profiles.json']))['tree']['weights'] is None
for k,v in meta['inputs'].items():
 if k in ['tree-config','tree.pt']:continue
 if k.startswith('Reports/'):assert sha(Path(k))==v
 else:assert blob('object-detection-demo/'+k)==v
assert sha(g/'staging-season-willow/fixture.json')==read(lab/'source-input.json')['replayBinding'].lower()
subprocess.run([sys.executable,base/'verify_inputs.py',parent],check=True,stdout=subprocess.PIPE)
def mapping(p,count):
 rows=read(p)['payloadFiles']
 m={x['path']:x['sha256'] for x in rows}
 assert len(m)==len(rows)==count
 return m
expected=mapping(base/'candidate-input.json',1858)
expected['Assets/Editor/HciSeasonTreeChecks.cs']=sha(d/'willow.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs']=sha(d/'TreeLive.cs.txt')
expected['Assets/Editor/Miti360TreeHciReplay.cs.meta']=sha(d.parent/'gust-20261218/Miti360TreeHciReplay.cs.meta')
expected['Assets/Scripts/MagicMR/ParkController.cs']=sha(Path('Assets/Scripts/MagicMR/ParkController.cs'))
assert expected['Assets/Scripts/MagicMR/ParkController.cs']=='0a7ec969d9aa2b3fe9694a2e5a30d3e61caf16aac3ef3a8e835cdf916594d104'
for path in ["Assets/Scripts/Perception/ParkStereoReceiver.cs","Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs"]:expected[path]=sha(Path(path))
assert expected==mapping(lab/'source-input.json',1860)
before=read(base/'before.json')
assert len(before)==1840 and before=={p.relative_to(project).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (project/folder).rglob('*') if p.is_file()}
def iou(a,b):
 x,y,u,v=a
 X,Y,U,V=b
 z=max(0,min(u,U)-max(x,X))*max(0,min(v,V)-max(y,Y))
 return z/((u-x)*(v-y)+(U-X)*(V-Y)-z)
size=960
assert 'Inference: device=cpu imgsz='+str(size)+' ' in (lab/'service.log').read_text(errors='replace')
assert meta['inputs']['tree.pt']==read(d.parent/'tree-miti-distance-20261221/plan.json')['models'][0]['sha256']
assert (out/'result.txt').read_text().startswith('PASS: Tree PICF scale measurement;')
route=(out/'route.txt').read_text()
assert 'BridgeStereoFusion.unity locator' in route and 'ParkTree.unity tree profile' in route
log=list(csv.DictReader((out/'frames.tsv').read_text().splitlines(),delimiter='\t'))
packets=[json.loads(l) for l in (out/'live.jsonl').read_text().splitlines()]
assert len(log)==len(packets)==20
proof=[out/f for f in ['live.jsonl','frames.tsv','result.txt','route.txt']]+[lab/f for f in ['source-input.json','service.log','service-resources.json','bounded.ps1']]+[g/run/'unity.log',g/run/'resources.json']
report=dict(source=parent,size=size,run=run,inputs=meta['inputs'],verified=len(expected),restored=len(before),proof={p.name:sha(p) for p in proof},minGiB=min(x['freeRAMGiB'] for x in guard['samples']+meta['samples']),samples=[])
calibration=read(Path(read(g/'staging-season-willow/fixture.json')['path'])/'input.json')
prev=0
for j,sub in enumerate(['000002','000003','000005','000002']):
 batch='pilot' if j<3 else 'confirm'
 obs=read(d.parent/('public-tree-miti360-'+batch+'-20261122')/'result.json')['observations'][int(sub)-1]
 for k in ['intrinsics','baselineMetres']:assert obs[k]==calibration[k]
 group=log[5*j:5*j+5]
 reps=packets[5*j:5*j+5]
 for i,(a,b) in enumerate(zip(group,reps)):
  assert a['sample']==(sub if j<3 else '../public-tree-miti360-confirm-20261122/'+sub)
  assert int(a['frame'])==b['frame_id']==j*5+i+2 and b['timestamp']>prev
  prev=b['timestamp']
  assert b['scene']=='tree' and b['status']=='OK' and b['model_validation']==cfg['validation']
  assert b['weights_sha256']==meta['inputs']['tree.pt'] and b['height']==480 and b['width']==640
  assert b['detections']==reps[0]['detections']
  assert all(x['class_name']=='Tree' for x in b['detections'])
  if a['tracked']:
   assert i>=2 and a['status'].startswith('TRANSLATION_ONLY') and .2<=float(a['depth'])<=3
   assert any(x['instance_id']==a['tracked'] and x['confidence']>=.5 for x in b['detections'])
  if a['selected']:assert i==4 and a['tracked']==a['selected']
 last=group[-1]
 picked=[x for x in reps[-1]['detections'] if x['instance_id']==last['selected']]
 match=iou(picked[0]['bbox'],obs['annotationBox']) if picked else None
 sample=dict(batch=batch,folder=sub,box=obs['annotationBox'],selectedIoU=match,frames=group,detections=reps[-1]['detections'])
 report['samples'].append(sample)
 print(size,batch,sub,len(sample['detections']),last['depth'],match)
old=read(d.parent/'tree-picf-scale-20261221/picf-960.json')
assert old['inputs']==report['inputs']
for j,(a,b) in enumerate(zip(old['samples'],report['samples'],strict=True)):
 def stripID(row):return [{k:v for k,v in box.items() if k!='instance_id'} for box in row['detections']]
 assert stripID(a)==stripID(b)
 if j==2:
  assert a['selectedIoU']<.5 and b['selectedIoU'] is None
  assert all(not f['tracked'] and 'insufficient reciprocal tree matches' in f['status'] for f in b['frames'])
 else:
  assert b['selectedIoU']==a['selectedIoU']>=.5
  assert [(f['depth'],bool(f['tracked'])) for f in a['frames']]==[(f['depth'],bool(f['tracked'])) for f in b['frames']]
report['changes']={p:expected[p] for p in ["Assets/Scripts/Perception/ParkStereoReceiver.cs","Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs"]}
report['medianMs']=statistics.median(float(x['ms']) for x in log)
print(report['minGiB'],report['medianMs'])
(d/f'picf-{size}.json').write_text(json.dumps(report,indent=2)+'\n')
