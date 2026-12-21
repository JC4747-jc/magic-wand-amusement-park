from pathlib import Path
import sys,tempfile,os,json,hashlib,collections
sys.path.insert(0,'Tools')
from score_six_boxes import iou
import cv2,numpy as np,check_pet_stereo_pixels as probe
cv2.setNumThreads(1)
os.environ['DOTNET_PROCESSOR_COUNT']='1'
d=Path(__file__).resolve().parent
root=d.parent
hist=root/'pet-history-20261221'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
assert sha(hist/'checks.json')=='9f7496cde6fdd58e8d91cc3edb53f3d77e879ee9358ded2fc215fc61156783e5'
proof=read(hist/'checks.json')
versions={x['path']:x['sha256'] for x in read(root/'android-bud-20261222/candidate-input.json')['payloadFiles']}
sources={p.relative_to(Path.cwd()).as_posix():sha(p) for p in [probe.MATCHER,probe.RECEIVER]}
assert all(versions[k]==v for k,v in sources.items())
assert sha(Path('Tools/score_six_boxes.py'))==proof['score']
crop='--crop' in sys.argv
images={}
for n,digest in proof['truthInputs'].items():
 if not n.endswith('truth.json'):continue
 assert sha(root/n)==digest
 for c in read(root/n)['clips']:
  for f in c['frames']:
   images[c['subject']+'_'+str(f['frameIndex'])]=(c['species'],f)
assert len(images)==60
report=dict(sources=sources,probe=sha(Path(probe.__file__)),runs={})
with tempfile.TemporaryDirectory(dir='.codex-tmp') as tmp:
 work=Path(tmp).resolve()
 for k,(_,f) in images.items():
  for eye in ('left','right'):
   p=Path(f[eye]['path'])
   assert sha(p)==f[eye]['sha256']
   im=cv2.imdecode(np.frombuffer(p.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
   assert im.shape==(540,960,3)
   gray=cv2.cvtColor(cv2.resize(im[:,120:840] if crop else im,(640,480 if crop else 360),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
   (work/(k+eye)).write_bytes((gray if crop else cv2.copyMakeBorder(gray,60,60,0,0,cv2.BORDER_CONSTANT,value=110)).tobytes())
 cases=[];results=[]
 for model,v in proof['runs'].items():
  p=hist/(hist.name+'-736-'+model)/'rows.json'
  assert sha(p)==v['hashes']['rows.json']
  for r in read(p):
   k=r['source']
   if k not in images:continue
   species,f=images[k]
   assert f['left']['sha256']==v['frames'][k]
   for j,x in enumerate(r['reply']['detections']):
    if x['confidence']<.5:continue
    assert x['instance_id']
    ident=model+'_'+k+'_'+str(j)
    x1,y1,x2,y2=[z*2/3+(60 if i%2 else 0) for i,z in enumerate(x['bbox'])]
    if crop:x1,y1,x2,y2=[(z-(0 if i%2 else 120))*8/9 for i,z in enumerate(x['bbox'])]
    sx=min(24,int((x2-x1)*.3)-5);sy=min(16,int((y2-y1)*.3)-4)
    edge=x1<4 or y1<(4 if crop else 64) or x2>636 or y2>(476 if crop else 416)
    eligible=x1>=4 and y1>=4 and x2<=636 and y2<=476 and sx>=2 and sy>=2
    kind='outside' if iou(x['bbox'],f['truth'])<.5 else 'hit' if x['class']==species else 'wrong'
    row=dict(id=ident,model=model,frame=k,label=x['class'],kind=kind,edge=edge,eligible=eligible,confidence=x['confidence'])
    results.append(row)
    if k=='cat040_8':print('box',model,x1,y1,x2,y2,eligible)
    if eligible:
     for back in (False,True):
      cases.append(dict(Id=ident+str(back),Left=str(work/(k+'left')),Right=str(work/(k+'right')),X=round((x1+x2)*.5),Y=round((y1+y2)*.5),SpreadX=sx,SpreadY=sy,CheckLeftRight=back))
 out=probe.run_matcher(work,cases)
 assert len(out)==len(cases)
 for row in results:
  if not row['eligible']:continue
  for name,flag in [('standard',False),('reciprocal',True)]:
   m=out[row['id']+str(flag)]
   row[name]={k:m[k] for k in ['disparityPixels','acceptedSamples','confidence','reason','sampleGate']}
   row[name]['ok']=m['reason']=='OK' and m['sampleGate']
  if row['frame']=='cat040_8':print(row)
for model,v in proof['runs'].items():
 groups={}
 for kind in ['hit','wrong','outside']:
  rows=[r for r in results if r['model']==model and r['kind']==kind]
  groups[kind]=dict(total=len(rows),box=sum(r['eligible'] for r in rows),**{s:sum(r.get(s,{}).get('ok',False) for r in rows) for s in ['standard','reciprocal']},edgePassed=sum(r['edge'] and r.get('standard',{}).get('ok',False) for r in rows))
 assert sum(g['total'] for g in groups.values())==sum(v['raw']['labeled'][:2])
 report['runs'][model]=groups
 print(model,groups)
report['boxes']=results
report['mapping']='crop' if crop else 'pad'
(d/('crop.json' if crop else 'results.json')).write_text(json.dumps(report,indent=2)+'\n')
