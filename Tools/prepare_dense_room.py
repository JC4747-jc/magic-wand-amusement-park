"""Pre-inference annotations for two previously held Commons photos. No split edits."""
import json, hashlib, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
if not __debug__: raise RuntimeError('Assertions required')
cv2.setNumThreads(1)
root=Path('.codex-tmp/yolo-training')
out=root/'room-dense-20261218'
out.mkdir(exist_ok=True)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
coverage=Path('Reports/six-review-674-20261218/coverage.json').read_bytes()
assert sha(coverage)=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
rows=json.loads(coverage)['rows']
known={x['image']:x['key'] for x in rows if x['key'].startswith('room/')}
assert len(known)==115
det=cv2.ORB_create(nfeatures=500)
def desc(raw):
    im=cv2.imdecode(np.frombuffer(raw,np.uint8),0)
    return det.detectAndCompute(im,None)[1]
features={}
def add(raw):
    h=sha(raw)
    if h in known and h not in features:features[h]=desc(raw)
for name in ['room-dev-bunks-20261218.zip','room-twins-20261218.zip']:
    with zipfile.ZipFile(root/name) as z:
        for n in z.namelist():
            if n.startswith('room/') and '/images/' in n:add(z.read(n))
for p in root.glob('room-*/wiki-*.jpg'):
    if len(features)==115:break
    add(p.read_bytes())
assert len(features)==115,len(features)
annotations=[
('room-places-20261217',167526092,'053a55f7b6c651bfd1d0fe0650db84e1ebf28af59e6e3da782341e1e78c415ef',
 'Round dining table, ten chairs. Exclude cropped service surface at far right.',
 [[78,193,325,306],[14,223,103,359],[39,199,81,273],[72,188,102,221],
 [121,178,155,202],[232,176,263,197],[279,181,308,205],[319,190,348,234],
 [274,224,354,361],[188,242,297,375],[72,242,188,375]]),
('room-eval-20261218',51221794,'46d213642a85580c07e7d8ba3ffde3273d75755286289bcf5496be36152b29fc',
 'One cloth-covered table, two end chairs and five per long side. Check rear chair separation.',
 [[0,101,374,375],[0,233,175,375],[0,146,80,194],[78,128,140,165],[153,111,195,140],
 [190,100,225,126],[218,95,247,115],[295,90,345,108],[350,104,380,205],
 [325,115,363,222],[303,124,347,250],[265,142,318,292],[217,174,294,375]])]
result=dict(status='HELD_DIAGNOSTIC_ONLY',training_approved=False,accepted_for_deployment=False,
            coverage=sha(coverage),names=['chair','couch','bed','dining table'],records=[])
matcher=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
for stem,uid,h,note,boxes in annotations:
    src=Path('TrainingData/'+stem+'.json')
    rec=next(t for t in json.loads(src.read_bytes())['held'] if t['id']==uid)
    raw=Path(rec['path']).read_bytes()
    assert sha(raw)==rec['sha256']==h and rec['status']=='HOLD_NOT_NEGATIVE'
    assert all(t['image']!=h and str(uid) not in t['key'] for t in rows)
    a=desc(raw)
    matches=sorted([(sum(m.distance<40 for m in matcher.match(a,b)),known[k]) for k,b in features.items() if b is not None],reverse=True)
    im=Image.open(rec['path']).convert('RGB')
    w,H=im.size
    assert [w,H]==rec['size']==[500,375]
    draw=ImageDraw.Draw(im)
    labels=[]
    for i,(x,y,X,Y) in enumerate(boxes):
        assert 0<=x<X<=w and 0<=y<Y<=H
        c=0 if i else 3
        xywh=[(x+X)/(2*w),(y+Y)/(2*H),(X-x)/w,(Y-y)/H]
        line=str(c)+' '+' '.join(f'{v:.9f}' for v in xywh)
        cx,cy,b,d=map(float,line.split()[1:])
        assert list(map(round,[(cx-b/2)*w,(cy-d/2)*H,(cx+b/2)*w,(cy+d/2)*H]))==boxes[i]
        labels.append(line)
        color=['yellow','cyan','lime','orange','magenta'][i%5]
        draw.rectangle(boxes[i],outline=color,width=1)
        draw.text((x+1,y),str(i),fill=color,stroke_width=1,stroke_fill='black')
    payload=('\n'.join(labels)+'\n').encode()
    (out/f'{uid}.txt').write_bytes(payload)
    im.save(out/f'{uid}.png')
    result['records'].append(dict(**rec,manifest=str(src.as_posix()),manifest_sha=sha(src.read_bytes()),
        boxes_xyxy=boxes,label_sha=sha(payload),review=note,orb_top3=matches[:3]))
    print(uid,len(boxes),matches[:3])
target=Path('Reports/room-dense-20261218/labels.json')
target.parent.mkdir(exist_ok=True)
target.write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(sha(target.read_bytes()))
