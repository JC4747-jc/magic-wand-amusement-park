from pathlib import Path as P
import hashlib,json,subprocess,math,statistics
d=P(__file__).parent
work=P('.codex-tmp')/d.name
source='dc7f7e7180ca519aed5b28f8eef0f8e4982e4159'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(n):return subprocess.check_output(['git','show',source+':'+n])
def iou(a,b):
 x,y,u,v=a
 X,Y,U,V=b
 z=max(0,min(u,U)-max(x,X))*max(0,min(v,V)-max(y,Y))
 return z/((u-x)*(v-y)+(U-X)*(V-Y)-z)
assert blob('Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs')==(work/'StereoPatchMatcher.cs').read_bytes()
receiver=blob('Assets/Scripts/Perception/ParkStereoReceiver.cs')
assert (work/'Program.cs').read_text().split('string DepthFailure')[1].strip()[:-1].strip() in receiver.decode().replace('\r','')
assert not json.loads(blob('object-detection-demo/scene_profiles.json'))['tree']['weights']
cases=[]
out=dict(source=source,probe={k:sha(work/k) for k in ['Program.cs','Probe.csproj','StereoPatchMatcher.cs','bin/Release/net11.0/Probe.dll']},receiver=hashlib.sha256(receiver).hexdigest(),runs={},groups={})
for label,run,plan,runner in [
 ('pilot','tree-baseline-miti-scale-20261221',d.parent/'tree-miti-distance-20261221/plan.json',d/'pilot.py.txt'),
 ('confirm','tree-baseline-miti-scale-confirm-20261221-2',d/'confirm.json',P('Tools/compare_tree_miti_scale.py')),
 ('base','tree-baseline-miti-distance-20261221',d.parent/'tree-miti-distance-20261221/plan.json',P('Tools/compare_tree_miti_distance.py'))]:
 rp=P('.codex-tmp/yolo-training/artifacts')/run/'report.json'
 meta=d.parent/run/'resources.json'
 r,a,b=read(meta),read(rp),read(plan)
 assert not r['guardStop'] and r['exitCode']==0 and a['status']=='DIAGNOSTIC_COMPLETED'
 assert r['runnerSha256']==sha(runner)==a['admission']['runner_sha256']
 assert r['launcherSha256']==sha(P('Tools')/(('compare_tree_miti_distance' if label=='base' else 'compare_tree_miti_scale')+'_bounded.ps1'))
 assert a['plan_sha256']==sha(plan) and not a['training_started'] and not a['production_activated']
 assert all(sha(P(k))==v for k,v in b['protected_inputs'].items())
 out['runs'][label]=dict(run=run,report=sha(rp),resources=sha(meta),plan=sha(plan),runner=sha(runner),minGiB=min(x['freeRAMGiB'] for x in r['samples']))
 batch='confirm' if label=='confirm' else 'pilot'
 observations=read(d.parent/('public-tree-miti360-'+batch+'-20261122')/'result.json')['observations']
 sizes={'base':[640],'pilot':[416,512,800,960,1280],'confirm':[416,512,640,800,960,1280]}[label]
 for m,spec in zip(a['models'],b['models'],strict=True):
  assert sha(P(spec['path']))==spec['sha256']==m['sha256'] and m['name']==spec['name']
  assert len(m['images'])==len(sizes)*9
  for j,item in enumerate(m['images']):
   row=b['diagnostic_images'][j%9]
   obs=observations[j%9]
   path=P(row['source_path'])
   assert item['image_id']==obs['folder']==row['image_id']==path.parent.name
   assert item['targets']==[obs['annotationBox']] and sha(path)==obs['files']['left.jpg']==row['sha256']==a['input_hashes'][row['source_path']]
   for k in ['left.gray','right.gray']:assert sha(path.parent/k)==obs['files'][k]
   size=item.get('imgsz',640)
   assert size==sizes[j//9]
   key=f"{batch}-{m['name']}-{size}"
   rec=dict(id=obs['folder'],boxes=[],inferenceMs=item['speed_ms']['inference'])
   out['groups'].setdefault(key,[]).append(rec)
   for i,pred in enumerate(item['predictions']):
    if pred['confidence']<.5:continue
    x,y,u,v=pred['xyxy']
    sx=min(24,math.floor((u-x)*.3)-5)
    sy=min(16,math.floor((v-y)*.3)-4)
    box=dict(**pred,iou=iou(pred['xyxy'],obs['annotationBox']),case=f"{key}-{j%9}-{i}")
    rec['boxes'].append(box)
    if x<4 or y<4 or u>636 or v>476 or min(sx,sy)<2:
     box['failure']='clipped or small'
     continue
    cases.append(dict(Id=box['case'],Left=str(path.parent/'left.gray'),Right=str(path.parent/'right.gray'),Fx=obs['intrinsics'][0],Baseline=obs['baselineMetres'],CenterX=round((x+u)/2),CenterY=round((y+v)/2),SpreadX=sx,SpreadY=sy,MinDepth=.2,MaxDepth=3,CheckLeftRight=False))
inp=work/'cases.json'
inp.write_text(json.dumps(cases))
raw=subprocess.check_output(['dotnet',str(work/'bin/Release/net11.0/Probe.dll'),str(inp)],timeout=45)
assert len({sha(P(a['Left'])) for a in cases})<=18
assert len({row['sha256'] for plan in (d/'confirm.json',d.parent/'tree-miti-distance-20261221/plan.json') for row in read(plan)['diagnostic_images']})==18
results={a['Id']:a for a in json.loads(raw)}
assert len(results)==len(cases)
out.update(cases=len(cases),caseHash=sha(inp),response=hashlib.sha256(raw).hexdigest(),summary={})
for key,rows in sorted(out['groups'].items()):
 assert len(rows)==9
 hits=[];located=[];other=[];multi=[]
 for row in rows:
  good=0
  for b in row['boxes']:
   if 'failure' not in b:
    v=results.pop(b['case'])
    b.update(failure=v['failure'],depth=v['estimate']['depthMeters'],samples=v['estimate']['acceptedSamples'])
   if not b['failure']:
    good+=1
    if b['iou']<.5:other.append(row['id'])
  if good>1:multi.append(row['id'])
  if any(b['iou']>=.5 for b in row['boxes']):hits.append(row['id'])
  if any(b['iou']>=.5 and not b['failure'] for b in row['boxes']):located.append(row['id'])
 out['summary'][key]=dict(hits=hits,located=located,unmatchedLocatedBoxes=other,multi=multi,medianMs=statistics.median(r['inferenceMs'] for r in rows))
 if located or multi:print(key,len(hits),located,len(other),multi)
assert not results and len(out['groups'])==60
out['dual']=[]
for key,items in out['groups'].items():
 for row in items:
  boxes=[b for b in row['boxes'] if not b['failure']]
  if len(boxes)<2:continue
  a,b=boxes
  out['dual'].append(dict(group=key,id=row['id'],overlap=iou(a['xyxy'],b['xyxy']),depthGap=abs(a['depth']-b['depth']),bothMatch=min(a['iou'],b['iou'])>=.5))
print(out['dual'])
(d/'results.json').write_text(json.dumps(out,indent=1)+'\n')

