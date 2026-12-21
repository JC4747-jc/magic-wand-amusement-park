"""Native-image diagnostic only. Never feed arbitrary image coordinates to the stereo receiver."""
from prepare import here,root,sha,read,build,scripts,hashlib,json
import math
from frame import framed
import sys
assert sys.argv[1:] in ([],['--frame'])
frame=bool(sys.argv[1:])
prefix='frame-' if frame else ''
job='tree-baseline-sapling-'+prefix+'20261221'
p=build()
assert p==read(here/'plan.json')
for path,h in p['protected_inputs'].items():assert sha(root/path)==h
runner=read(here/(prefix+'report.json'))
guard=read(here/(prefix+'resources.json'))
assert sha(here/(prefix+'report.json'))==sha(root/'.codex-tmp/yolo-training/artifacts'/job/'report.json')
assert sha(here/(prefix+'resources.json'))==sha(here.parent/job/'resources.json')
assert guard['runId']==job and guard['exitCode']==0 and not guard['guardStop']
assert guard['inferenceAttempted'] and not guard['trainingAttempted'] and not guard['acceptedForDeployment']
for file,src in (framed() if frame else scripts()).items():
    assert hashlib.sha256(src.encode()).hexdigest()==guard['runnerSha256' if file.endswith('.py') else 'launcherSha256']
assert runner['admission']['runner_sha256']==guard['runnerSha256']
assert runner['plan_sha256']==sha(here/'plan.json') and runner['status']=='DIAGNOSTIC_COMPLETED'
assert runner['protected_inputs_unchanged'] and not runner['training_started'] and not runner['production_activated']
assert runner['input_hashes']=={r['source_path']:r['sha256'] for r in p['diagnostic_images']}
receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
assert sha(root/receiver)=='fe0f7899b2710675d786c641c569fd119e81518d38deb2c7c9a31f449b320195'
def iou(a,b):
    def area(t):return (t[2]-t[0])*(t[3]-t[1])
    cross=math.prod(max(0,min(a[i+2],b[i+2])-max(a[i],b[i])) for i in (0,1))
    return cross/(area(a)+area(b)-cross)

def measure(row,b):
    x,y,u,v=b['xyxy']
    w,h=row['size']
    if frame:
        w,h=640,480
    assert 0<=x<u<=w and 0<=y<v<=h and .39899<=b['confidence']<=1
    a=iou(row['target'],b['xyxy'])
    edge=min(x,y,w-u,h-v)<4
    if frame:
        assert min(math.floor((u-x)*.3)-5,math.floor((v-y)*.3)-4)>=2
    return dict(iou=a,confidence=b['confidence'],edge=edge,hit=a>=.5 and b['confidence']>=.5)

if frame:
    for row in p['diagnostic_images']:
        w,h=row['size']
        ratio=min(640/w,480/h)
        tw,th=round(w*ratio),round(h*ratio)
        dx,dy=(640-tw)//2,(480-th)//2
        assert [tw,th,dx,dy]==runner['frames'][row['image_id']]
        row['target']=[v*th/h+dy if i%2 else v*tw/w+dx for i,v in enumerate(row['target'])]
cases=[]
for model,spec in zip(runner['models'],p['models'],strict=True):
    assert model['name']==spec['name'] and model['sha256']==spec['sha256']==sha(root/spec['path'])
    assert model['relevant_names'][str(model['tree_class_id'])]=='Tree'
    for (size,row),item in zip([(s,r) for s in (640,960) for r in p['diagnostic_images']],model['images'],strict=True):
        assert item['imgsz']==size and item['image_id']==row['image_id'] and len(item['predictions'])<=8
        boxes=[measure(row,b) for b in item['predictions']]
        kept=[b for b in boxes if b['confidence']>=.5]
        good=any(b['hit'] for b in kept)
        outcome='hit' if good else 'off' if kept else 'low' if boxes else 'none'
        cases.append(dict(model=model['name'],size=size,image=item['image_id'],boxes=boxes,outcome=outcome,
                          isolated=good and len(kept)==1,interior=any(b['hit'] and not b['edge'] for b in kept)))
assert len(cases)==56
for spec in p['models']:
    rows=[c for c in cases if c['model']==spec['name']]
    print(spec['name'],[(c['outcome'],round(max((b['iou'] for b in c['boxes']),default=0),3)) for c in rows])
print('edge hits',sum(c['outcome']=='hit' and not c['interior'] for c in cases))
results=dict(source='5fbfd834bcced1b574c98ba47deae105af3e340a',receiver=sha(root/receiver),cases=cases,
             minRAMGiB=min(t['freeRAMGiB'] for t in guard['samples']),
             minGpuMiB=min(t['gpu_free_bytes'] for t in runner['resource_samples'])//1048576,
             approved=False)
out=here/(prefix+'checks.json')
if not out.exists():out.write_bytes(json.dumps(results,indent=2).encode())
assert results==read(out)
print(sha(out),results['minRAMGiB'],results['minGpuMiB'])
