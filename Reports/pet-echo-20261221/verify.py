from pathlib import Path as P
from PIL import Image
import json,hashlib,subprocess,shutil
d=P(__file__).parent
parent='c3841036773573c3e711ca077ceb3e85cba0e7b5'
project=P('D:/MagicMRSourceCandidate/20261120')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
base=read(d.parent/'android-rain-20261221/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
payload=read(d.parent/'android-rain-20261221/candidate-input.json')['payloadFiles']
import sys
subprocess.run([sys.executable,d.parent/'android-rain-20261221/verify_inputs.py',parent],check=True)
edits={}
actor='Assets/Scripts/MagicMR/ParkActor.cs'
edits[actor]=sha(P(actor))
for row in payload:
 if row['path'] in edits:row['sha256']=edits[row['path']]
report={}
comparison=Image.new("RGB",(960,1440))
prior=read(d.parent/"pet-stars-20261220/checks.json")
for species in ['dog','cat']:
 dog=species=='dog'
 run=d.name+'-'+species+'-r1'
 r=d/run
 folder='pet-live-'+('dog-' if dog else '')+'metric'
 out=project/'.codex-tmp'/(folder+'-checks-'+run)
 group='bridge-live-pet-'+('dog-' if dog else '')+'metric'
 log=d.parent/group/run
 fixture=d.parent/(group+'-20261123-'+('v1' if dog else 'v6'))/'editor-input.json'
 src=read(r/'source-input.json')
 assert src['replayBinding'].lower()==sha(fixture)
 for frame in read(fixture)['frames']:
  for name,h in frame['files'].items():assert sha(r/'fixture'/('%05d'%int(frame['source']))/name)==h.lower()
 rows=src['payloadFiles']
 assert len(rows)==1866 and rows[:1858]==payload
 metric='Assets/Editor/PetLiveRecognitionMetric.cs'
 for x in rows[1858:]:
  k=x['path']
  assert x['sha256']==(sha(P('.codex-tmp')/d.name/k) if k==metric else blob(k)),k
 assert sha(d/'PetLiveRecognitionMetric.cs.txt')==sha(P('.codex-tmp')/d.name/metric)
 svc=read(r/'service-resources.json')
 res=read(log/'resources.json')
 assert svc['nativeExit']==0 and not svc['guardStops'] and svc['sourceBase']==parent
 assert sha(r/'service.log')==svc['serviceLogSha256']
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
 for k,h in svc['inputs'].items():
  if k not in ('cat-config','yolo11s.pt'):assert blob('object-detection-demo/'+k)==h
 weights=svc['inputs']['yolov8n.pt' if dog else 'yolo11s.pt']
 trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
 assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
 path=out/'live-picf-replies.jsonl'
 responses=[json.loads(line) for line in path.read_text().splitlines()]
 ids=set()
 for i,f in enumerate(responses):
  assert f['frame_id']==i+1 and f['scene']=='pet' and f['status']=='OK' and f['weights_sha256']==weights
  if i:
   assert responses[i-1]['timestamp']<f['timestamp']
   hit,=[t for t in f['detections'] if t['confidence']>=.5]
   assert hit['class']==species.title()
   ids.add(hit['instance_id'])
 assert len(ids)==1 and len(responses)>20
 assert [x.split()[1] for x in trace.splitlines() if x.startswith('Recognized ')]==['Appearance','Agency','Rule','Deconstruction','Agency']
 for text in ["Dream stars 1: count=16","Dream stars 2: count=20","Reward: 8 hearts, 16 echoes",'Same actor, dream content and affection restored on third observation','increased affection from 1 to 2 once','Reset cleared','Before loss:']:assert text in trace
 gaps=[float(x.split()[-1].rstrip('.')) for x in trace.splitlines() if x.startswith('Nearest star centers')]
 assert len(gaps)==2 and min(gaps)>.021
 for n in ['trace.txt','result.txt']:shutil.copyfile(out/n,d/(species+'-'+n))
 shots=sorted(out.glob('*.png'))
 assert len(shots)==9
 sheet=Image.new('RGB',(960,900))
 for i,p in enumerate(shots):
  img=Image.open(p).convert('RGB')
  img.thumbnail((320,300))
  sheet.paste(img,(320*(i%3)+(320-img.width)//2,300*(i//3)))
 sheet.save(d/(species+'.png'))
 for row,name in enumerate(['Agency.png','Rule.png']):
  old=out.parent/(folder+'-checks-'+prior['runs'][species]['run'])/name
  assert sha(old)==prior['runs'][species]['hashes'][name]
  for col,path0 in enumerate([old,out/name]):
   shot=Image.open(path0).convert('RGB')
   assert shot.size==(800,600)
   comparison.paste(shot.resize((480,360),Image.Resampling.LANCZOS),(col*480,360*(2*int(dog)+row)))
 report[species]=dict(run=run,nearestCenters=gaps,responses=len(responses),identity=list(ids),inputs=svc['inputs'],fixture=sha(fixture),minGiB=min(s['freeRAMGiB'] for s in svc['samples']+res['samples']),hashes={p.name:sha(p) for p in [path,r/'fixture/input.json',r/'source-input.json',log/'resources.json',log/'unity.log',r/'service-resources.json',r/'service.log',*shots]})
 print(species,len(responses),report[species]['minGiB'])
comparison.save(d/'comparison.png')
(d/'checks.json').write_text(json.dumps(dict(parent=parent,actor=sha(P(actor)),test=sha(P('.codex-tmp')/d.name/metric),runs=report),indent=2)+'\n')




