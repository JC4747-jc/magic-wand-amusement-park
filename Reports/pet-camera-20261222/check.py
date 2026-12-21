from pathlib import Path
import subprocess,sys,tempfile,os,json,hashlib,collections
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
crop=True
proof['runs']['default']=dict(frames=proof['runs']['candidate']['frames'],weights=sha(Path('object-detection-demo/yolov8n.pt')))
for p,h in versions.items():
 if p.endswith(('PicoStereoCapture.cs','PicoYoloFrameSender.cs','ParkContentBuilder.cs','ParkStereoReceiver.cs','BridgeStereoBuild.cs','PicoYoloFrameSender.cs.meta','BridgeStereoFusion.unity')):
  assert sha(Path(p))==h
  sources[p]=h
assert len(sources)==8
scene=Path('Assets/Scenes/BridgeStereoFusion.unity').read_text(encoding='utf8')
guid=Path('Assets/Scripts/Perception/PicoYoloFrameSender.cs.meta').read_text().split('guid: ')[1].splitlines()[0]
assert scene.count(guid)==1
sender=scene.split(guid)[1].split('---')[0]
for key,val in dict(JpegQuality=90,MaxLongEdge=640,MaxSendFps=10,FlipVerticallyBeforeEncode=1).items():
 assert 'm_'+key+': '+str(val)+'\n' in sender
images={};mapped={};partial=[];truth={}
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
   if eye=='left':
    rgb=im[30:510,160:800]
    ok,b=cv2.imencode('.jpg',rgb,[cv2.IMWRITE_JPEG_QUALITY,90])
    assert ok
    mapped[k]=hashlib.sha256(b).hexdigest()
    a,y,c,z=f['truth']
    if a<160 or c>800 or y<30 or z>510:partial.append(k)
    truth[k]=[max(0,a-160),max(0,y-30),min(640,c-160),min(480,z-30)]
    assert truth[k][0]<truth[k][2] and truth[k][1]<truth[k][3]
   b,g,r=cv2.split(im[30:510,160:800].astype(np.uint16))
   gray=((77*r+150*g+29*b)>>8).astype(np.uint8)
   (work/(k+eye)).write_bytes(gray.tobytes())
 cases=[];results=[]
 for model,v in proof['runs'].items():
  lab=d/(d.name+'-center-640-'+model)
  p=lab/'rows.json'
  data=read(lab/'inputs.json')
  inp=data['inputs']
  for n,h in data['files'].items():
   file=Path('object-detection-demo')/n
   if file.as_posix() not in sources:
    blob=subprocess.check_output(['git','show','41636287e079689fa2c01d65ea5febabe7d957a8:'+file.as_posix()])
    assert hashlib.sha256(blob).hexdigest()==h,n
   else:assert sources[file.as_posix()]==h
   sources[file.as_posix()]=h
  assert data['cmd'][data['cmd'].index('--imgsz')+1]=='640'
  assert all(inp['mapped-'+k]==h for k,h in mapped.items())
  assert all(inp[k]==h for k,h in v['frames'].items())
  assert inp['weight']==v['weights']
  rows=read(p)
  assert len(rows)==210 and set(r['source'] for r in rows)==set(v['frames'])
  assert all((r['reply']['width'],r['reply']['height'],r['reply']['weights_sha256'],r['reply']['status'])==(640,480,v['weights'],'OK') for r in rows)
  res=read(lab/'resources.json')
  assert not res['guards']
  report.setdefault('inputs',{})[model]=dict(weight=inp['weight'],hashes={n:sha(lab/n) for n in ['inputs.json','resources.json','rows.json','service.log']},minFreeGiB=min(x[1] for x in res['samples']),maxRssMiB=max(x[2] for x in res['samples']))
  for r in read(p):
   k=r['source']
   if k not in images:continue
   species,f=images[k]
   assert f['left']['sha256']==v['frames'][k]
   for j,x in enumerate(r['reply']['detections']):
    if x['confidence']<.5:continue
    assert x['instance_id']
    ident=model+'_'+k+'_'+str(j)
    x1,y1,x2,y2=x['bbox']
    sx=min(24,int((x2-x1)*.3)-5);sy=min(16,int((y2-y1)*.3)-4)
    edge=x1<4 or y1<(4 if crop else 64) or x2>636 or y2>(476 if crop else 416)
    eligible=x1>=4 and y1>=4 and x2<=636 and y2<=476 and sx>=2 and sy>=2
    kind='outside' if iou(x['bbox'],truth[k])<.5 else 'hit' if x['class']==species else 'wrong'
    row=dict(box=x["bbox"],id=ident,model=model,frame=k,label=x['class'],kind=kind,edge=edge,eligible=eligible,confidence=x['confidence'])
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
 report['runs'][model]=groups
 print(model,groups)
report.update(partialOnCrop=partial,boxes=results,framework=sha(d/'compare.py'))
report['mapping']='center-640x480-jpeg90'
(d/'results.json').write_text(json.dumps(report,indent=2)+'\n')
