from pathlib import Path
import hashlib,json
base=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def iou(a,b):
    def area(q):return (q[2]-q[0])*(q[3]-q[1])
    intersection=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return intersection/(area(a)+area(b)-intersection)
inputs=read(base/'s640/inputs.json')
def score(frames,limit):
    tp={'Cockroach':0,'Spider':0}
    misses=[];false=[];other=[]
    for name,row in inputs.items():
        boxes=[b for b in frames[name] if b[1]>=limit]
        if row['truth'] is None:
            if boxes:other.append(name)
            continue
        truth=row['truth']
        for label,box in truth:
            same=[(iou(box,d[2]),j) for j,d in enumerate(boxes) if d[0]==label]
            best,index=max(same,default=(0,-1))
            if best>=.5:
                tp[label]+=1
                boxes.pop(index)
            else:misses.append(name)
        false.extend([name]*len(boxes))
    return dict(tp=tp,misses=misses,extra=false,context=other)
def run():
    assert len(inputs)==98 and sum(x['truth'] is not None for x in inputs.values())==24
    out={};allframes={}
    for d in sorted(base.glob('s[0-9]*')):
        cfg=read(d/'profiles.json')['bugs']
        resources=read(d/'resources.json')
        rows=read(d/'rows.json')
        assert not resources['guards'] and read(d/'inputs.json')==inputs
        assert len(rows)==len(inputs) and {x['source'] for x in rows}==set(inputs)
        frames={}
        for i,row in enumerate(rows,1):
            f=row['reply']
            assert f['status']=='OK' and f['scene']=='bugs' and f['frame_id']==i
            assert f['weights_sha256']==('185c29586ab0f07fee5f845fe6daccf7bc648996916d4ab27a331347bcaa5f1b' if d.name=='s640silver' else read(base.parent/'park-candidates-7773b5fa/pins.json')['bugs']['sha256'])
            frames[row['source']]=[[b['class'],b['confidence'],b['bbox']] for b in f['detections']]
        allframes[d.name]=frames
        out[d.name]=dict(sizes=cfg['inference_size'],frames=frames,hashes={n:sha(d/n) for n in ['profiles.json','resources.json','rows.json','service.log','inputs.json']},
          freeGiB=min(x[1] for x in resources['samples']),rssMiB=max(x[2] for x in resources['samples']),
          scores={str(t):score(frames,t) for t in (.5,.65)})
    return out,allframes
if __name__=='__main__':
    out,frames=run()
    for k,v in out.items():
        for t,m in v['scores'].items():print(k,t,m['tp'],len(m['extra']),len(m['context']))
    pairs={}
    for other in ['s800','s960','s640silver']:
        paired={}
        for name,boxes in frames['s640'].items():
            unused=list(frames[other][name])
            paired[name]=[]
            for b in sorted(boxes,key=lambda x:-x[1]):
                overlap,idx=max(((iou(b[2],c[2]),i) for i,c in enumerate(unused) if b[0]==c[0]),default=(0,-1))
                if overlap>=.5:
                    paired[name].append(b)
                    unused.pop(idx)
        pairs[other]=score(paired,.5)
        print(other,pairs[other]['tp'],len(pairs[other]['extra']),len(pairs[other]['context']))
    (base/'scores.json').write_bytes(json.dumps(dict(inputs=inputs,runs=out,paired=pairs),ensure_ascii=True,separators=(',',':')).encode())
