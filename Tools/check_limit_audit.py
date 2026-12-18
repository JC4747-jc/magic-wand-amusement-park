"""Compare identical training images with two scene output limits."""
import io, hashlib, json, zipfile
from pathlib import Path
from PIL import Image, ImageDraw
from score_six_boxes import iou

if not __debug__:
    raise RuntimeError("Assertions required")
root = Path('.codex-tmp/yolo-training')
folder = Path('Reports/six-win-compare-limitaudit-20261218-1')
prior = Path('Reports/six-win-compare-trainaudit-20261218-2/comparison.json')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def trace(row, field, check):
    left = set(range(len(row['gt'])))
    counts = {k:dict(tp=0,fp=0,fn=0) for k in row[check]}
    matches = []
    for name,conf,box in sorted(row[field], key=lambda x:-x[1]):
        overlap,k = max(((iou(box,b),i) for i,(c,b) in enumerate(row['gt'])
                         if c==name and i in left), default=(0,None))
        if overlap>=.5:
            left.remove(k)
            counts[name]['tp']+=1
            matches.append(k)
        else:
            counts[name]['fp']+=1
            matches.append(None)
    for k in left:
        counts[row['gt'][k][0]]['fn']+=1
    assert counts==row[check]
    return matches

source = folder/'comparison.json'
a,b,g = [json.loads(p.read_bytes()) for p in (prior,source,folder/'resources.json')]
assert b['baseline']==sha(prior) and b['status']==a['status']=='COMPARED_DEVELOPMENT_ONLY'
assert g['exitCode']==0 and not g['guardStop'] and g['runId']==b['run_id']
assert sha(Path('Tools/compare_train_dev.py'))==b['runner']==g['runnerSha256']
assert sha(Path('Tools/compare_six_bounded.ps1'))==g['launcherSha256']
assert all(a[k]==b[k] for k in ('inputs','coverage','config','torch','gpu','policy'))
out = dict(source=sha(source),baseline=sha(prior),changes={},frames=0)
for scene,n in [('plant',47),('room',77)]:
    old,new = (data['scenes'][scene] for data in (a,b))
    assert all(old[k]==new[k] for k in ('archive','fit','run','weight'))
    assert old['profile']['max_det']==8 and new['profile']==dict(old['profile'],max_det=16)
    assert len(old['rows'])==len(new['rows'])==n
    archive = root/('room-dev-bunks-20261218.zip' if scene=='room' else 'six-dev-650-r2-20261218.zip')
    assert sha(archive)==new['archive']
    with zipfile.ZipFile(archive) as z:
        files = {Path(k).stem:k for k in z.namelist() if k.startswith(scene+'/train/images/')}
        for x,y in zip(old['rows'],new['rows']):
            assert all(x[k]==y[k] for k in ('index','key','role','size','image','gt'))
            assert x['pred']==y['pred'][:8] and len(y['pred'])<=16
            out['frames']+=1
            for row in (x,y):
                kept = []
                for p in sorted(row['pred'], key=lambda t:-t[1]):
                    if all(p[0]!=q[0] or iou(p[2],q[2])<=.5 for q in kept):
                        kept.append(p)
                assert sorted(kept)==sorted(row['filtered'])
                raw = trace(row,'pred','counts')
                post = trace(row,'filtered','post')
                assert set(raw)-{None}==set(post)-{None}
            if x==y:
                continue
            idx = y['index']
            assert y['pred']==sorted(y['pred'],key=lambda p:-p[1])
            additions = []
            data = z.read(files[y['key'].split('/')[1]])
            assert hashlib.sha256(data).hexdigest()==y['image']
            im = Image.open(io.BytesIO(data)).convert('RGB')
            draw = ImageDraw.Draw(im)
            for _,box in y['gt']:
                draw.rectangle(box,outline='cyan',width=1)
            for j,p in enumerate(y['pred'][8:],8):
                name,conf,box = p
                kept = p in y['filtered']
                color = 'lime' if raw[j]!=None else ('red' if kept else 'orange')
                draw.rectangle(box,outline=color,width=3)
                draw.text(box[:2],str(j+1),fill=color,stroke_width=1,stroke_fill='black')
                additions.append(dict(rank=j+1,name=name,conf=conf,gt=raw[j],kept=kept,
                    best=max((iou(box,t) for c,t in y['gt'] if c==name),default=0)))
                print(idx,j+1,name,round(conf,3),raw[j],kept,round(additions[-1]['best'],3))
            out['changes'][idx]=additions
            im.thumbnail((740,520))
            im.save(root/f'limit-{idx}.png')
assert set(out['changes'])=={51,22,50,65,69}
(folder/'delta.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(min(s['freeRAMGiB'] for s in g['samples']),max(s['ownedTreeRSSMiB'] for s in g['samples']))

