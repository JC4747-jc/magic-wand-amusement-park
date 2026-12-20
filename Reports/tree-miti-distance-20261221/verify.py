from pathlib import Path as P
import json,hashlib,subprocess
from PIL import Image,ImageDraw
d=P(__file__).parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def overlap(a,b):
 x,y,u,v=a
 X,Y,U,V=b
 intersection=max(min(u,U)-max(x,X),0)*max(min(v,V)-max(y,Y),0)
 return intersection/((u-x)*(v-y)+(U-X)*(V-Y)-intersection)
plan=read(d/'plan.json')
name='tree-baseline-miti-distance-20261221'
src=P('.codex-tmp/yolo-training/artifacts')/name/'report.json'
res=d.parent/name/'resources.json'
r=read(res)
a=read(src)
assert r['exitCode']==0 and not r['guardStop'] and a['status']=='DIAGNOSTIC_COMPLETED'
assert sha(P('Tools/compare_tree_miti_distance.py'))==r['runnerSha256']==a['admission']['runner_sha256']
assert sha(P('Tools/compare_tree_miti_distance_bounded.ps1'))==r['launcherSha256']
assert a['plan_sha256']==sha(d/'plan.json') and not a['training_started'] and not a['production_activated']
assert all(sha(P(k))==v for k,v in plan['protected_inputs'].items())
out=dict(source='ecdd626f0dfb305b9f3136d9b6ff7d801f54d206',report=sha(src),resources=sha(res),plan=a['plan_sha256'],sampleMinGiB=min(i['freeRAMGiB'] for i in r['samples']),models={})
assert not json.loads(subprocess.check_output(['git','show',out['source']+':object-detection-demo/scene_profiles.json']))['tree']['weights']
sheet=Image.new('RGB',(5*232,9*174))
for col,(m,s) in enumerate(zip(a['models'],plan['models'],strict=True)):
 assert sha(P(s['path']))==m['sha256']==s['sha256'] and m['name']==s['name']
 rows=[]
 for j,(item,sample) in enumerate(zip(m['images'],plan['diagnostic_images'],strict=True)):
  p=P(sample['source_path'])
  assert sha(p)==a['input_hashes'][sample['source_path']]==sample['sha256']
  b=read(p.parent/'input.json')['annotationBox']
  assert item['targets']==[b] and p.parent.name==item['image_id']==sample['image_id']
  image=Image.open(p).convert('RGB')
  draw=ImageDraw.Draw(image)
  draw.rectangle(b,outline='#00ff60',width=5)
  boxes=item['predictions']
  for box in boxes:
   assert box['confidence']>=.399
   draw.rectangle(box['xyxy'],outline='#ff5050',width=4)
  scores=[overlap(box['xyxy'],b) for box in boxes]
  best=max(scores,default=0)
  assert int(best>=.5)==item['counts']['tp']
  eligible=[(i,x) for i,x in enumerate(boxes) if x['confidence']>=.5]
  single=len(eligible)==1 and scores[eligible[0][0]]>=.5
  rows.append(dict(id=item['image_id'],bestIoU=round(best,4),singleAtHalf=single,boxes=boxes))
  tile=image.resize((232,174))
  ImageDraw.Draw(tile).text((4,1),f"{m['name']} {j+1}  IoU {best:.2f}",fill='white')
  sheet.paste(tile,(232*col,174*j))
 counts=dict(noBox=sum(not x['boxes'] for x in rows),missWithBox=sum(bool(x['boxes']) and x['bestIoU']<.5 for x in rows),hits=sum(x['bestIoU']>=.5 for x in rows),single=sum(x['singleAtHalf'] for x in rows))
 print(m['name'],counts)
 out['models'][m['name']]=dict(counts=counts,images=rows)
assert len(out['models'])==5 and len(rows)==9
sheet.save(d/'review.jpg',quality=93)
out['review']=sha(d/'review.jpg')
(d/'results.json').write_text(json.dumps(out,indent=2)+'\n')
