from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent
r=json.loads((d/'resources.json').read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((d/'boxes.json').read_bytes())==r['result']
for k,v in r['inputs'].items():
 assert sha(subprocess.check_output(['git','show',r['source']+':object-detection-demo/'+k]))==v
rows=json.loads((d/'boxes.json').read_bytes())
assert len(rows)==84
def identity(n,right=True):
 boxes=sorted(rows[n-1]['boxes'],key=lambda b:b['centerX'])
 return boxes[-1 if right else 0]['instance_id']
left,old,new=identity(2,False),identity(2),identity(72)
assert len({left,old,new})==3
for i,row in enumerate(rows,1):
 masked=23<=i<=24 or 35<=i<=70
 assert row['n']==i and row['edge']==(371 if masked else 640)
 assert row['weights']==r['inputs']['yolov8n.pt' if i%2==0 else 'weights/best_yolo26n_assgn2_v6_50e.pt']
 boxes=row['boxes']
 if i%2:
  assert not boxes
  continue
 assert all(b['class']=='PottedPlant' for b in boxes)
 assert identity(i,False)==left and min(b['centerX'] for b in boxes)<350
 assert len(set(b['instance_id'] for b in boxes))==len(boxes)
 if masked:assert len(boxes)==1
 else:
  assert max(b['centerX'] for b in boxes)>430 and identity(i)==(old if i<35 else new)
  assert all(b['instance_id'] not in {old,new} for b in sorted(boxes,key=lambda b:b['centerX'])[:-1])
gaps=[rows[j-1]['elapsed']-rows[i-1]['elapsed'] for i,j in [(22,26),(34,72)]]
assert 0<gaps[0]<3<gaps[1]
assert all(0<b['elapsed']-a['elapsed']<.65 for a,b in zip(rows[1:],rows[2:]))
print('PASS',gaps)
