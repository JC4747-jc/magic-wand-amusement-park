"""Target-only diagnostic labels. Unmarked areas must never be used as negatives."""
from pathlib import Path
import hashlib, json, zipfile
from PIL import Image,ImageDraw
import cv2,numpy as np
if not __debug__:raise RuntimeError('Assertions required')
cv2.setNumThreads(1)
root=Path('.codex-tmp/yolo-training')
out=root/'plant-dense-20261218'
out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(path):return json.loads(path.read_bytes())
coverage=Path('Reports/six-review-674-20261218/coverage.json')
assert sha(coverage.read_bytes())=='7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257'
rows=read(coverage)['rows']
known={r['image']:r['key'] for r in rows if r['key'].startswith('plant/')}
det=cv2.ORB_create(nfeatures=500)
matcher=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
def desc(raw):return det.detectAndCompute(cv2.imdecode(np.frombuffer(raw,np.uint8),0),None)[1]
features={}
with zipfile.ZipFile(root/'six-dev-650-r2-20261218.zip') as z:
    for n in z.namelist():
        if n.startswith('plant/') and '/images/' in n:
            raw=z.read(n)
            features[sha(raw)]=desc(raw)
assert set(features)==set(known) and len(features)==58
items=[
('plant-solo-20261217',40962447,'6957f4e7f24ca769b8faae4c74330c482fc5e8b9762632a8733750db0e7f6e64',
 'Upper ledge only, left through pot centered near x=675. Ignore obscured third pot, far end, floor pots and palms.',
 [[0,261,132,392],[100,261,216,376],[204,243,309,363],[281,251,381,353],
  [347,248,439,352],[417,247,494,336],[476,251,553,328],[524,249,599,324],
  [566,247,634,318],[608,247,672,313],[644,246,706,309]]),
('plant-solo-20261217',108987691,'cdfa210de01bc85003815a840c0b89f67c15ad450c2779499269ad8f21ac07be',
 'Eight plants on two shelves. Exclude partial plants along left border and empty rim at bottom right.',
 [[108,225,367,594],[335,249,578,609],[406,31,761,648],[657,170,960,599],
  [0,348,370,830],[285,403,539,855],[487,496,741,859],[649,470,876,853]]),
('plant-home-20261217',125417690,'be521193890fdf37a286627ccebf03a64874607d54d17a257bf663e94a2320dd',
 'Eight window plants. Tall branched plant counts once. Exclude fruit, reflection and background.',
 [[165,24,562,817],[498,45,712,633],[313,212,679,680],[567,284,941,664],
  [139,511,378,866],[232,686,363,920],[372,658,555,924],[516,579,767,929]])]
result=dict(status='PARTIAL_TARGETS_ONLY',training_approved=False,accepted_for_deployment=False,
            coverage=sha(coverage.read_bytes()),names=['PottedPlant'],records=[])
assigned=[x for p in Path('TrainingData').glob('*plant*.json') for x in read(p).get('records',[]) if isinstance(x,dict)]
for stem,uid,h,note,boxes in items:
    src=Path('TrainingData/'+stem+'.json')
    rec=next(t for t in read(src)['held'] if t.get('id')==uid)
    assert rec['status']=='HOLD_NOT_NEGATIVE' and rec['sha256']==h
    assert all(q.get('id')!=uid and q.get('sha256')!=h and q.get('source_page')!=rec['source_page'] for q in assigned)
    assert all(t['image']!=h and str(uid) not in t['key'] for t in rows)
    path=next(root.glob('plant-*/wiki-'+str(uid)+'.jpg'))
    raw=path.read_bytes()
    assert sha(raw)==h
    rec['path']=path.as_posix()
    a=desc(raw)
    matches=sorted([(sum(m.distance<40 for m in matcher.match(a,b)),known[k]) for k,b in features.items() if b is not None],reverse=True)
    im=Image.open(path).convert('RGB')
    w,H=im.size
    assert [w,H]==rec['size']
    draw=ImageDraw.Draw(im)
    labels=[]
    for i,(x,y,X,Y) in enumerate(boxes):
        assert 0<=x<X<=w and 0<=y<Y<=H
        line='0 '+' '.join(f'{v:.9f}' for v in [(x+X)/(2*w),(y+Y)/(2*H),(X-x)/w,(Y-y)/H])
        cx,cy,b,d=map(float,line.split()[1:])
        assert list(map(round,[(cx-b/2)*w,(cy-d/2)*H,(cx+b/2)*w,(cy+d/2)*H]))==boxes[i]
        labels.append(line)
        color=['yellow','cyan','lime','orange','magenta'][i%5]
        draw.rectangle(boxes[i],outline=color,width=2)
        draw.text((x+1,y),str(i+1),fill=color,stroke_width=1,stroke_fill='black')
    payload=('\n'.join(labels)+'\n').encode()
    (out/f'{uid}.partial.txt').write_bytes(payload)
    im.save(out/f'{uid}.png')
    result['records'].append(dict(**rec,manifest=src.as_posix(),manifest_sha=sha(src.read_bytes()),
        boxes_xyxy=boxes,label_sha=sha(payload),review=note,orb_top3=matches[:3]))
    print(uid,len(boxes),matches[:3])
target=Path('Reports/plant-dense-20261218/labels.json')
target.parent.mkdir(exist_ok=True)
target.write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(sha(target.read_bytes()))
