"""Replay class-aware matching against the exact model-selection and additional splits."""
import json,hashlib,math
from pathlib import Path
from collections import Counter

here=Path(__file__).resolve().parent
def read(path):
    raw=(here.parent/path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==pins[path],path
    return json.loads(raw)

def digest(rows):
    return hashlib.sha256(json.dumps(sorted(rows),separators=(',',':')).encode()).hexdigest()

def iou(a,b):
    area=lambda c:(c[2]-c[0])*(c[3]-c[1])
    assert all(c[0]<c[2] and c[1]<c[3] for c in [a,b])
    joint=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return joint/(area(a)+area(b)-joint)

def classify(truth,boxes,limit):
    assert len(truth)<=1
    for cls,score,box in boxes:
        assert cls in ('Cockroach','Spider') and 0<=score<=1 and all(map(math.isfinite,box))
    kept=[b for b in boxes if b[1]>=limit]
    if not truth:
        return ('background_fp' if kept else 'clear'),len(kept),None
    cls,gt=truth[0]
    best=max((iou(b,gt) for c,s,b in kept if c==cls),default=0)
    if best>=.5:return 'hit',len(kept)-1,best
    if any(c!=cls and iou(b,gt)>=.5 for c,s,b in kept):reason='class_swap'
    elif any(c==cls for c,s,b in kept):reason='poor_box'
    elif kept:reason='other_box'
    elif boxes:reason='below_threshold'
    else:reason='no_returned_box'
    return reason,len(kept),best

pins=json.loads((here/'pins.json').read_bytes())

def check():
    assert __debug__
    pos=read('bugs-positive-fit-20261221/candidate.json')
    split=read('bugs-neighbors-20261221/candidate.json')
    old=read('bugs-scale-7773b5fa/scores.json')
    new=read('bugs-negfit-7773b5fa/comparison.json')
    audit=read('bugs-negfit-7773b5fa/evidence.json')
    neg=read('bugs-negative-7773b5fa/negative.json')
    loaded=audit['runs']['bugs-win-negfit-7773b5fa']['loaded']
    valid=[r for r in pos['records'] if r[1]=='valid']
    train=[r for r in pos['records'] if r[1]=='train']
    empty=hashlib.sha256(b'').hexdigest()
    train+=[['bugs/'+r['key'].replace('/','-'),'train',r['sha256'],empty] for r in neg['records']]
    assert digest(train)==loaded['train']['membership'] and digest(valid)==loaded['valid']['membership']
    assert not {r[2] for r in train}&{r['hash'] for r in old['inputs'].values()}
    hashes={r[0]:r[2] for r in valid}
    extra={'bugs/'+k for k in pos['excluded_new_eval']}
    assert not extra & hashes.keys() and (len(extra),len(hashes))==(8,16)
    dev={}
    for x in split['items']:
        if x['split']!='dev':continue
        key='bugs/'+Path(x['source'].replace(chr(92),'/')).stem
        item=old['inputs'][key]
        assert key not in dev and item['hash']==x['image'] and item['truth']==x['truth']
        if key in hashes:assert hashes[key]==item['hash']
        dev[key]=item['truth']
    assert set(dev)==set(hashes)|extra
    results={}
    for lim in (.5,.65):
        groups={}
        for name,frames in [('prior',old['runs']['s640']['frames']),('trial',new['frames'])]:
            counts=Counter();rows={}
            for key,truth in sorted(dev.items()):
                group='selection' if key in hashes else 'additional'
                cls=truth[0][0] if truth else 'background'
                reason,fp,overlap=classify(truth,frames[key],lim)
                counts[group+'/'+cls+'/'+reason]+=1
                counts[group+'/false_boxes']+=fp
                rows[key]=[group,cls,reason,fp,overlap]
            ref=new['scores'][str(lim)]['before' if name=='prior' else 'after']
            assert sum(r[3] for r in rows.values())==len(ref['extra'])
            assert sorted(k for k,r in rows.items() if r[1]!='background' and r[2]!='hit')==sorted(ref['misses'])
            assert Counter(r[1] for r in rows.values() if r[2]=='hit')==ref['tp']
            groups[name]=dict(counts=counts,rows=rows)
        results[str(lim)]=groups
    return results

if __name__=='__main__':
    (here/'result.json').write_bytes(json.dumps(check(),indent=2).encode())
