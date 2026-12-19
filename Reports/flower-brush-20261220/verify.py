from pathlib import Path as P
from PIL import Image
import json,hashlib,subprocess,shutil
d=P('Reports/flower-brush-20261220')
a=P('Reports/android-style-20261219')
project=P('D:/MagicMRSourceCandidate/20261120')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
parent='a2c672a18e0a9693df4c1edc09aad016dfcfc87d'
ui='Assets/Scripts/Perception/ParkSharedInterface.cs'
test='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
original={r['path']:r['sha256'] for r in read(a/'candidate-input.json')['payloadFiles']}
original.update({k:blob(k) for k in read(P('Reports/android-flow-20261218/replay.json'))['extraEditorTests']})
assert len(original)==1864 and all(sha(project/k)==v.lower() for k,v in read(a/'before.json').items())
e=dict(parent=parent,inputs=sha(a/'candidate-input.json'),runtime=sha(P(ui)),editor=sha(P(test)),device=False,mode='Repeated public stereo pair, synthetic pose and hands. Plant uses live local CPU YOLO. ')
for n in [4]:
 plant=True
 run=f'flower-brush-20261220-v{n}' if plant else 'plant-guard-room-20261218-v1'
 out=project/'.codex-tmp'/(('park-plant-chain-checks-' if plant else 'bridge-room-chain-checks-')+run)
 r=d/run
 log=P('Reports')/('bridge-plant-live-20261123' if plant else 'bridge-room-chain-20261122')/run
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
 expected=original.copy()
 expected['Assets/Scripts/MagicMR/PointFlowerMorph.cs']=e['flower']=sha(P('Assets/Scripts/MagicMR/PointFlowerMorph.cs'))
 expected[test]=sha(P(test))
 expected['Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs']=sha(P('Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs'))
 expected[ui]=sha(P(ui))
 assert {row['path']:row['sha256'] for row in read(r/'source-input.json')['payloadFiles']}==expected
 trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
 proof=e[run]=dict(sha256={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',r/'source-input.json',out/'trace.txt',out/'result.txt']},minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']))
 if not plant:
  assert 'All four effects coexisted' in trace and 'Fresh A changed' in trace
  continue
 svc=read(r/'service-resources.json')
 assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
 assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
 path=out/'live-picf-replies.jsonl'
 rows=[json.loads(l) for l in path.read_text().splitlines()]
 assert len(rows)>80 and all(r['frame_id']==i+1 and r['scene']=='plant' and r['status']=='OK' and r['weights_sha256']==svc['inputs']['yolov8n.pt'] and (r['width'],r['height'])==(640,480) and len(r['detections'])==2 and all(x['class']=='PottedPlant' for x in r['detections']) for i,r in enumerate(rows))
 assert all(x['timestamp']<y['timestamp'] for x,y in zip(rows,rows[1:]))
 ids={tuple(sorted(x['instance_id'] for x in r['detections'])) for r in rows}
 assert len(ids)==1 and len(set(next(iter(ids))))==2
 # The one directly centered particle now lights up in place. The other 314 must still move.
 assert trace.count('Accepted ')==8 and 'displaced 314 of 2048' in trace and 'tracked plant expired' in trace
 if plant:assert 'Plant preview returned after expiry' in trace
 pix={}
 for f in sorted([*out.glob('main-*.png'),out/'scatter.png',out/'return.png',*[out/(shape+'-'+phase+'.png') for shape in ('cube','ring','flower') for phase in ('rest','burst','undo')]]):
  alpha=Image.open(f).getchannel('A').crop((365,262,835,615))
  count=sum(alpha.histogram()[31:])
  assert 5000<count<40000
  pix[f.name]=dict(alphaOver30=count,sha256=sha(f))
  if plant:shutil.copyfile(f,d/f.name)
 assert len(pix)==21 and trace.index("scatter.png")<trace.index("return.png") and 'All 2048 rendered particles regrouped' in trace
 def span(f):
  im=Image.open(f).convert('RGB')
  xy=[(x,y) for x in range(550,792) for y in range(215,398) if max(im.getpixel((x,y)))>65]
  return [max(x for x,y in xy)-min(x for x,y in xy)+1,min(y for x,y in xy),len(xy)]
 levels=[span(d/(f+'.png')) for f in ['main-flower-3','scatter','return','main-flower-4']]
 print(levels,len(rows),proof['minFreeGiB'])
 assert levels[1][0]>levels[2][0]>levels[3][0] and levels[1][0]>1.8*levels[0][0] and abs(levels[0][0]-levels[3][0])<10
 proof.update(widthTopPixels=levels,measurementOrder=['sphere','scatter','return','regroup'],pixelROI=[550,215,792,398],maxRGBAbove=65)
 assert trace.count('Mid-burst Undo accepted.')==3 and trace.count('all 2048 positions, colors and sizes restored.')==3
 proof['shapeSpans']={}
 for shape in ['cube','ring','flower']:
  seq=[span(d/(shape+'-'+phase+'.png')) for phase in ('rest','burst','undo')]
  print(shape,seq)
  assert seq[1][0]>1.45*max(seq[0][0],seq[2][0])
  proof['shapeSpans'][shape]=seq
 proof.update(replies=len(rows),weight=svc['inputs']['yolov8n.pt'],service=sha(r/'service-resources.json'),jsonl=sha(path),roi=[365,262,835,615],frames=pix)
 assert trace.count('paused, resumed and regrouped 2048 points')==3
 proof['brush']={}
 assert trace.count('Moving brush: jump=')==1 and 'restored=2048' in trace
 frames=[]
 for i in range(36):
  f=out/f'brush-{i:02}.png'
  im=Image.open(f)
  assert im.size==(320,320) and im.getchannel('A').getbbox()
  proof['brush'][f.name]=sha(f)
  frames.append(im.convert('RGB'))
 assert len(set(proof['brush'].values()))>=28
 frames[0].save(d/'brush.gif',save_all=True,append_images=frames[1:],duration=50,loop=0)
 proof['preview']=sha(d/'brush.gif')
 if plant:shutil.copyfile(out/'trace.txt',d/'trace.txt')
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print('PASS',sha(d/'checks.json'))

