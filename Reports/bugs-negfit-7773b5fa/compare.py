from pathlib import Path
import json,hashlib

def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def iou(a,b):
    area=lambda c:(c[2]-c[0])*(c[3]-c[1])
    overlap=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return overlap/(area(a)+area(b)-overlap)

base=Path(__file__).resolve().parent
prior=read(base.parent/'bugs-scale-7773b5fa/scores.json')
lab=base/'check'
before=prior['runs']['s640']
inputs=prior['inputs']
truth=read(lab/'inputs.json')
assert len(truth)==105 and all(truth[k]==v for k,v in inputs.items())
rows=read(lab/'rows.json')
assert len(rows)==105 and set(truth)=={r['source'] for r in rows}
candidate=read(Path('.codex-tmp/yolo-training/artifacts/bugs-win-negfit-7773b5fa/report.json'))
frames={}
for i,row in enumerate(rows,1):
    f=row['reply']
    assert f['frame_id']==i and f['status']=='OK' and f['weights_sha256']==candidate['best']
    frames[row['source']]=[[b['class'],b['confidence'],b['bbox']] for b in f['detections']]
def score(pred,limit):
    tp={'Cockroach':0,'Spider':0}
    misses=[];false=[];other=[]
    for name,row in sorted(inputs.items()):
        boxes=[b for b in pred[name] if b[1]>=limit]
        if row['truth'] is None:
            if boxes:other.append(name)
            continue
        assert len(row['truth'])<=1
        for label,box in row['truth']:
            best,index=max(((iou(box,d[2]),j) for j,d in enumerate(boxes) if d[0]==label),default=(0,-1))
            if best>=.5:
                tp[label]+=1
                boxes.pop(index)
            else:misses.append(name)
        false.extend([name]*len(boxes))
    return dict(tp=tp,misses=misses,extra=false,context=other)
summary={}
for t in (.5,.65):
    old=score(before['frames'],t)
    assert old==before['scores'][str(t)]
    after=score(frames,t)
    summary[str(t)]=dict(before=old,after=after)
    print(t,after)
train={k:b for k,b in frames.items() if k.startswith('train/')}
assert len(train)==7
print('train',[(k,len(v)) for k,v in train.items() if v])
out=dict(frames=frames,scores=summary,weight=candidate['best'],inputs={p.name:sha(p) for p in lab.glob('*.json')})
(base/'comparison.json').write_bytes(json.dumps(out,indent=1).encode())
