from pathlib import Path
import json,hashlib
d=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
base=read(d/'checks.json')
e=dict(source=base['parent'],checks=sha(d/'checks.json'),runs={},clips={})
for n in (1,2,3,4):
 r=d/(d.name+'-r'+str(n))
 artifacts={p.name:sha(p) for p in r.iterdir() if p.is_file()}
 if n==3:assert artifacts==base['artifacts']
 assert not read(r/'resources.json')['guards']
 rows=read(r/'rows.json')
 assert len(rows)==(22 if n%2 else 40)
 assert all(x['reply']['weights_sha256']==base['files']['yolov8n.pt'] for x in rows)
 cases={}
 for x in rows:
  if '-' not in x['source']:continue
  k=x['source']
  labels=[det['class'] for det in x['reply']['detections']]
  assert cases.setdefault(k,labels)==labels
 if cases:
  assert len(cases)==18
  for k in cases:
   clip=k.split('-')[0]+'.m2ts'
   if clip not in e['clips']:e['clips'][clip]=sha(Path('.codex-tmp/stereo-pet-public-20261121')/clip)
 e['runs'][r.name]=dict(files=artifacts,predictions=cases)
assert len(e['clips'])==6
(d/'audit.json').write_text(json.dumps(e,indent=2)+'\n')
