"""Separate training candidate for the rock-background cockroach. Never edit the source."""
from pathlib import Path
from PIL import Image, ImageDraw
from zipfile import ZipFile
import io, json, hashlib
if not __debug__:raise RuntimeError('Assertions required')
sha=lambda b:hashlib.sha256(b).hexdigest()
root=Path('.codex-tmp/yolo-training')
out=Path('.codex-tmp/bugs-lineage')
key='inat-photo-746683950'
lineage=Path('Reports/bugs-lineage-20261218/lineage.json').read_bytes()
assert sha(lineage)=='1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec'
data=json.loads(lineage)
record,=[r for r in data['records'] if r['key']==key]
assert record['split']=='train'
path=Path('TrainingData/bugs-'+record['manifest']+'.json')
assert sha(path.read_bytes())==data['inputs'][path.as_posix()]
row=json.loads(path.read_bytes())['records'][record['index']]
assert row['key']==key and row['boxes'][0]['xyxy_px']==[98,195,969,650]
assert sha(Path(row['source_path']).read_bytes())==record['original'] and row['size']==[1024,768]
with ZipFile(root/'six-dev-650-r2-20261218.zip') as z:
    raw=z.read('bugs/train/images/'+key+'.jpg')
    old=z.read('bugs/train/labels/'+key+'.txt')
assert sha(raw)==record['image'] and sha(old)==record['label']
im=Image.open(io.BytesIO(raw)).convert('RGB')
assert im.size==(640,480)
def decode(b):
    c,x,y,w,h=map(float,b.split())
    assert c==0
    return list(map(round,[(x-w/2)*640,(y-h/2)*480,(x+w/2)*640,(y+h/2)*480]))
def project(box):return [round(v*5/8) for v in box]
assert decode(old)==project(row['boxes'][0]['xyxy_px'])
proposal=[114,135,901,661]
l,t,r,b=project(proposal)
new=('0 %.9f %.9f %.9f %.9f\n'%((l+r)/1280,(t+b)/960,(r-l)/640,(b-t)/480)).encode()
assert decode(new)==project(proposal)
draw=ImageDraw.Draw(im)
for label,color in [(old,'orange'),(new,'cyan')]:
    x,y,X,Y=decode(label)
    draw.rectangle((x,y,X-1,Y-1),outline=color,width=2)
im.save(out/'foot.png')
(out/(key+'.proposed.txt')).write_bytes(new)
(out/'foot.json').write_bytes(json.dumps(dict(key=key,source=record['original'],image=record['image'],
    old_label=sha(old),new_label=sha(new),before=decode(old),after=decode(new),source_proposal=proposal,
    preview=sha((out/'foot.png').read_bytes()),approved=False),indent=2).encode())
