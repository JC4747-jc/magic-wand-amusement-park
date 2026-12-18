"""Inspect geometric leads and emit a separate, unapproved YOLO correction."""
from PIL import Image,ImageDraw,ImageOps
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,hashlib

if not __debug__:raise RuntimeError('Assertions required')
root=Path('.codex-tmp/yolo-training')
out=Path('.codex-tmp/room-local')
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=Path('TrainingData/room-bunks-20261218.json').read_bytes()
assert sha(manifest)=='9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0'
coverage=Path('Reports/six-review-674-20261218/coverage.json').read_bytes()
matches=(out/'matches.json').read_bytes()
data=json.loads(matches)
assert data['coverage']==sha(coverage)=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
rows={r['key']:r for r in json.loads(coverage)['rows']}
probes={}
for p in ['TrainingData/overlap-stress-20261218.json','TrainingData/room-twins-20261218.json']:
    for r in json.loads(Path(p).read_bytes())['records']:
        if r.get('profile','room')=='room': probes['room/probe-'+str(r['id'])]=Path(r['path'])
with ZipFile(root/'room-dev-bunks-20261218.zip') as z:
    keys={'room/'+Path(k).stem:k for k in z.namelist() if '/images/' in k}
    def load(key):
        b=z.read(keys[key]) if key in keys else probes[key].read_bytes()
        assert sha(b)==rows[key]['image']
        return Image.open(BytesIO(b)).convert('RGB')
    leads=[r for r in data['pairs'] if r[2][0]>=3]
    page=Image.new('RGB',(960,166*((len(leads)+1)//2)),'#17191e')
    for i,(a,b,_,mirror) in enumerate(leads):
        for j,key in enumerate([a,b]):
            im=ImageOps.contain(load(key),(237,143))
            if mirror and not j:im=ImageOps.mirror(im)
            x,y=i%2*480+j*240,i//2*166
            page.paste(im,(x+(240-im.width)//2,y+17))
            ImageDraw.Draw(page).text((x+4,y),str(i)+' '+key)
    page.save(out/'leads.jpg',quality=95)
    key='room/bunks-7535533'
    im=load(key)
    w,h=im.size
    before=z.read(keys[key].replace('/images/','/labels/').replace('.jpg','.txt'))
    assert sha(before)==rows[key]['label']
    original=next(r for r in json.loads(manifest)['records'] if r['id']==7535533)
    assert original['sha256']==rows[key]['image']
    boxes=original['boxes'].copy()
    boxes[1]=[0,111,204,155,296]
    boxes[2]=[0,282,239,402,335]
    boxes[3]=[0,425,207,465,335]
    draw=ImageDraw.Draw(im)
    lines=before.decode().splitlines()
    assert len(lines)==len(boxes)==7
    def decode(line):
        c,u,v,s,t=map(float,line.split())
        return [int(c),round((u-s/2)*w),round((v-t/2)*h),round((u+s/2)*w),round((v+t/2)*h)]
    assert list(map(decode,lines))==original['boxes']
    for i,(c,x,y,X,Y) in enumerate(boxes):
        if i not in (1,2,3):continue
        assert c==0 and 0<=x<X<=w and 0<=y<Y<=h
        lines[i]='%d %.7f %.7f %.7f %.7f'%(c,(x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
        draw.rectangle((x,y,X-1,Y-1),outline='cyan')
    assert list(map(decode,lines))==boxes
    im.save(out/'candidate.png')
    new=('\n'.join(lines)+'\n').encode()
    (out/'bunks-7535533.txt').write_bytes(new)
    report=dict(key=key,image=rows[key]['image'],source=sha(manifest),matches=sha(matches),
        previous_label=sha(before),candidate_label=sha(new),original=original['boxes'],candidate=boxes,
        approved=False,leads=len(leads),overlay=sha((out/'candidate.png').read_bytes()),sheet=sha((out/'leads.jpg').read_bytes()))
    (out/'candidate.json').write_bytes(json.dumps(report,indent=2).encode())

