"""Check a full reviewer return. No write to the training or frozen data."""
from build_blind_queue import read,report,require,Path,json,Counter
import sys,copy

def check(doc,q,names):
    require(doc['version']==q['version'] and isinstance(doc['reviewer'],str) and doc['reviewer'].strip(),'reviewer/version')
    answers=doc['answers']
    require(set(answers)=={x['hash'] for x in q['mapping']},'missing or unknown photos')
    counts=Counter()
    for item in q['mapping']:
        key=item['key']
        a=answers[item['hash']]
        status,boxes=a['status'],a['boxes']
        require(status in ('positive','negative','hold') and type(boxes)==list,key)
        require(status=='hold' or (status=='positive')==bool(boxes),key)
        w,h=item['size']
        seen=set()
        for box in boxes:
            label,x,y,X,Y=box
            require(label in names[key.split('/')[0]] and all(type(v)==int for v in box[1:]),key)
            require(0<=x<X<=w and 0<=y<Y<=h and tuple(box) not in seen,key)
            seen.add(tuple(box))
        counts[status]+=1
    return dict(counts=counts,approved=False)

def unique(items):
    d=dict(items)
    require(len(d)==len(items),'duplicate JSON keys')
    return d

if __name__=='__main__':
    q=read(report/'queue.json','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b')
    names=read('Reports/six-test-lock-20261218/test.json','69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')['names']
    if sys.argv[1]!='--self-test':
        print(check(json.loads(Path(sys.argv[1]).read_bytes(),object_pairs_hook=unique),q,names))
    else:
        r=q['mapping'][0]
        k=r['hash']
        box=[names[r['key'].split('/')[0]][0],1,1,10,10]
        doc=dict(version=q['version'],reviewer='fixture',answers={x['hash']:dict(status='hold',boxes=[]) for x in q['mapping']})
        doc['answers'][k]=dict(status='positive',boxes=[box])
        require(check(doc,q,names)==dict(counts={'positive':1,'hold':91},approved=False),'fixture')
        for op in [lambda d:d.update(version='old'),lambda d:d['answers'].pop(k),lambda d:d.update(reviewer=' '),
                   lambda d:d['answers'][k].update(status='pending'),lambda d:d['answers'][k].update(status='negative'),
                   lambda d:d['answers'][k].update(boxes=[]),lambda d:d['answers'][k].update(boxes=[box,box]),
                   lambda d:d['answers'][k].update(boxes=[['other',1,1,4,4]]),
                   lambda d:d['answers'][k].update(boxes=[[box[0],1,1,99999,4]])]:
            sample=copy.deepcopy(doc)
            op(sample)
            try:check(sample,q,names)
            except ValueError:continue
            raise AssertionError('invalid return accepted')
        print('PASS fixture and 9 rejections')
