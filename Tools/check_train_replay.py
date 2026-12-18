"""Recount training-only detections and render private QA thumbnails."""
import hashlib, io, json, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

if not __debug__:
    raise RuntimeError('Run with assertions')
folder = Path('Reports/six-win-compare-trainaudit-20261218-2')
root = Path('.codex-tmp/yolo-training')
local = Path('.codex-tmp/train-audit')
local.mkdir(exist_ok=True)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def iou(a,b):
    def area(x):
        return max(0,x[2]-x[0])*max(0,x[3]-x[1])
    common = area([f(x,y) for f,x,y in zip((max,max,min,min),a,b)])
    return common/(area(a)+area(b)-common)

def recount(row, field, check):
    gt = row['gt']
    left = set(range(len(gt)))
    actual = {name:dict(tp=0,fp=0,fn=0) for name in row[check]}
    extra = []
    for j,(name,_,box) in sorted(enumerate(row[field]), key=lambda x:-x[1][1]):
        value,k = max(((iou(box,gt[i][1]),i) for i in left if gt[i][0]==name),default=(0,None))
        if value>=.5:
            left.remove(k)
            actual[name]['tp']+=1
        else:
            actual[name]['fp']+=1
            extra.append(j)
    for k in left:
        actual[gt[k][0]]['fn']+=1
    assert actual==row[check]
    return left,extra

source = folder/'comparison.json'
d = json.loads(source.read_bytes())
guard = json.loads((folder/'resources.json').read_bytes())
assert d['status']=='COMPARED_DEVELOPMENT_ONLY' and guard['exitCode']==0 and guard['guardStop'] is None
assert guard['runnerSha256']==d['runner']==sha(Path('Tools/compare_train_dev.py'))
assert guard['launcherSha256']==sha(Path('Tools/compare_six_bounded.ps1'))
out = dict(source=sha(source),scenes={})
seen = set()
cases = []
for scene,n in dict(plant=47,tree=47,statue=106,room=77).items():
    block = d['scenes'][scene]
    assert len(block['rows'])==n
    archive = root/('room-dev-bunks-20261218.zip' if scene=='room' else 'six-dev-650-r2-20261218.zip')
    assert sha(archive)==block['archive']
    total = Counter()
    issues = []
    with zipfile.ZipFile(archive) as z:
        files = {Path(k).stem:k for k in z.namelist() if k.startswith(scene+'/train/images/')}
        assert len(files)==n
        for row in block['rows']:
            assert row['role'] in ('train','added') and row['index'] not in seen
            seen.add(row['index'])
            raw = z.read(files[row['key'].split('/')[1]])
            assert hashlib.sha256(raw).hexdigest()==row['image']
            keep = []
            for p in sorted(row['pred'],key=lambda x:-x[1]):
                if all(p[0]!=q[0] or iou(p[2],q[2])<=.5 for q in keep):
                    keep.append(p)
            assert sorted(keep)==sorted(row['filtered'])
            miss,fp = recount(row,'pred','counts')
            after,extra = recount(row,'filtered','post')
            count = len(row['gt'])
            small = set()
            for i,(_,b) in enumerate(row['gt']):
                x,y,X,Y = map(round,b)
                if min(X-x,Y-y)*640<48*max(row['size']):
                    small.add(i)
            total.update(dict(frames=1,gt=count,tp=count-len(miss),fp=len(fp),fn=len(miss),
                small=len(small),small_fn=len(miss&small),multi=count if count>=2 else 0,
                multi_fn=len(miss) if count>=2 else 0, empty=int(not count),empty_fp=len(fp) if not count else 0,
                post_fn=len(after),post_fp=len(extra),lost=len(after-miss)))
            if miss or fp or after or extra:
                issues.append(dict(index=row['index'],key=row['key'],miss=sorted(miss),fp=fp,
                    post_miss=sorted(after),post_fp=extra,lost=sorted(after-miss)))
                cases.append((int(bool(after-miss)),len(miss),row,raw))
    print(scene,dict(total))
    out['scenes'][scene]=dict(total=dict(total),issues=issues)
(folder/'recount.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
cases.sort(key=lambda t:t[:2],reverse=True)
for start in range(0,len(cases),9):
    sheet = Image.new('RGB',(990,765),'#101722')
    draw = ImageDraw.Draw(sheet)
    for i,(_,_,row,raw) in enumerate(cases[start:start+9]):
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        assert list(im.size)==row['size']
        im.thumbnail((326,230))
        x,y = i%3*330,i//3*255
        sheet.paste(im,(x,y))
        draw.text((x,y+232),str(row['index'])+' '+row['key'],'white')
        def rect(b,c):
            draw.rectangle([v*im.size[j%2]/row['size'][j%2]+(x,y)[j%2] for j,v in enumerate(b)],outline=c,width=2)
        for _,b in row['gt']:
            rect(b,'cyan')
        for p in row['pred']:
            rect(p[2],'orange' if p in row['filtered'] else '#ff0088')
    sheet.save(local/f'{start}.png')
print('issues',len(cases),min(s['freeRAMGiB'] for s in guard['samples']),max(s['ownedTreeRSSMiB'] for s in guard['samples']))
