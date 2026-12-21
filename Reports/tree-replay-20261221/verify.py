from prepare import build,launchers,sha,here,read,Path,json

def load(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))

def iou(a,b):
    def area(r):return (r[2]-r[0])*(r[3]-r[1])
    overlap=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return overlap/(area(a)+area(b)-overlap)

def score(predictions,targets):
    boxes=sorted((p for p in predictions if p['confidence']>=.5),key=lambda p:-p['confidence'])
    remaining=list(targets)
    for p in boxes:
        if remaining:
            hit=max(remaining,key=lambda b:iou(p['xyxy'],b))
            if iou(p['xyxy'],hit)>=.5:remaining.remove(hit)
    return dict(boxes=len(boxes),trigger=int(bool(boxes)),hits=len(targets)-len(remaining),miss=len(remaining))

plan=build()
assert plan==load(here/'plan.json')
rows=plan['diagnostic_images']
for row in rows:assert sha(row['source_path'])==row['sha256']
for k,v in plan['protected_inputs'].items():assert sha(k)==v
for spec in plan['models']:assert sha(spec['path'])==spec['sha256']
run='tree-baseline-replay-20261221'
root=Path('.codex-tmp/yolo-training/artifacts')
r=read(here/'report.json',sha(root/run/'report.json'))
g=read(here/'resources.json',sha(here.parent/run/'resources.json'))
for name,s in launchers().items():
    import hashlib
    assert hashlib.sha256(s.encode()).hexdigest()==g['runnerSha256' if name.endswith('.py') else 'launcherSha256']
assert g['runId']==run and g['exitCode']==0 and not g['guardStop'] and not g['trainingAttempted']
assert r['status']=='DIAGNOSTIC_COMPLETED' and r['protected_inputs_unchanged'] and not r['production_activated']
assert r['admission']['runner_sha256']==g['runnerSha256'] and r['plan_sha256']==sha(here/'plan.json')
assert r['input_hashes']=={row['source_path']:row['sha256'] for row in rows}
new,old=r['models']
assert [v['sha256'] for v in r['models']]==[v['sha256'] for v in plan['models']]
ctx=read(here.parent/'tree-context-20261221/report.json','b05cce73e6d884c3d93cf57603613fb3c539b105fc7dc72b6b54563a7dfe7831')
assert ctx['models'][0]['sha256']==old['sha256']
prior=list(ctx['models'][0]['images'])
refs=read(here.parent/'tree-miti-scale-20261221/results.json','d5cb4e6555df6009c6f578f44a5045fe24cf7ed84d3c9b5256055ec536426cc3')
for group,split in [('base','pilot'),('confirm','confirm')]:
    ref=refs['runs'][group]
    before=read(root/ref['run']/'report.json',ref['report'])['models'][0]
    assert before['sha256']==old['sha256']
    for item in before['images']:
        if item.get('imgsz',640)!=640:continue
        row=rows[len(prior)]
        assert row['source_path']==item['source_path'] and [b['xyxy_pixels'] for b in row['boxes']]==item['targets']
        prior.append(dict(image_id=split+'/'+item['image_id'],predictions=item['predictions']))
assert len(prior)==106
prior+=old['images']
cases=[]
for row,a,b in zip(rows,prior,new['images'],strict=True):
    assert row['image_id']==a['image_id']==b['image_id']
    case=dict(id=a['image_id'],split=row['split'])
    for key,v in [('old',a),('new',b)]:
        targets=[box['xyxy_pixels'] for box in row.get('boxes',[])]
        case[key]=score(v['predictions'],targets)
        if not targets and row['split']!='tree':
            del case[key]['hits'],case[key]['miss']
    cases.append(case)
summary={}
for group,part in [('context',cases[:88]),('miti',cases[88:106]),('tree',cases[106:])]:
    summary[group]={k:{metric:sum(c[k][metric] for c in part) for metric in part[0][k]} for k in ('old','new')}
evidence=dict(source='ffde7c92c29cec991114779419bbc8cc77209479',approved=False,summary=summary,cases=cases,
              minFreeGiB=min(t['freeRAMGiB'] for t in g['samples']),seconds=g['seconds'])
print(summary,evidence['minFreeGiB'],g['seconds'])
target=here/'checks.json'
if not target.exists():target.write_bytes(json.dumps(evidence,indent=2).encode())
assert evidence==load(target)
from scale import scale
run='tree-baseline-replay960-20261221'
r=read(here/'report960.json',sha(root/run/'report.json'))
g=read(here/'resources960.json',sha(here.parent/run/'resources.json'))
for name,s in scale().items():
    assert hashlib.sha256(s.encode()).hexdigest()==g['runnerSha256' if name.endswith('.py') else 'launcherSha256']
assert g['runId']==run and g['exitCode']==0 and not g['guardStop'] and not g['trainingAttempted']
assert r['status']=='DIAGNOSTIC_COMPLETED' and r['protected_inputs_unchanged'] and not r['production_activated']
assert r['admission']['runner_sha256']==g['runnerSha256'] and r['plan_sha256']==sha(here/'plan.json')
assert r['input_hashes']=={row['source_path']:row['sha256'] for row in rows[88:106]}
assert r['imgsz']==960 and len(r['models'])==1 and r['models'][0]['sha256']==new['sha256']
previous=[]
for group in ['pilot','confirm']:
    ref=refs['runs'][group]
    before=read(root/ref['run']/'report.json',ref['report'])['models'][0]
    assert before['sha256']==old['sha256']
    previous.extend(item for item in before['images'] if item['imgsz']==960)
checks=[]
for row,a,b in zip(rows[88:106],previous,r['models'][0]['images'],strict=True):
    targets=[box['xyxy_pixels'] for box in row['boxes']]
    assert row['source_path']==a['source_path'] and a['targets']==targets and row['image_id']==b['image_id']
    checks.append(dict(id=b['image_id'],old=score(a['predictions'],targets),new=score(b['predictions'],targets)))
print([(c['id'],c['old']['hits'],c['new']['hits']) for c in checks if c['old']['hits'] or c['new']['hits']])
print(g['seconds'],min(t['freeRAMGiB'] for t in g['samples']))
scale_file=here/'checks960.json'
if not scale_file.exists():scale_file.write_bytes(json.dumps(checks,indent=2).encode())
assert load(scale_file)==checks
