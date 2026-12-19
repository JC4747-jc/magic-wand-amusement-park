"""Check both original review pages and merge versioned review exports locally."""
from collections import Counter,defaultdict
import json,sys
from pathlib import Path
from review_six_674 import intake,unique
from materialize_six_candidates import target,template,verify,require,pinned,sha,canonical,save
from windows_statue_training_policy import digest

root=Path('.codex-tmp/yolo-training')
out=Path('Reports/joint-review-20261219')
pages={'six-review-716':'b42b3e8eab3635a236625acfcb7cfff0784ecce6d58689b52723385754a1e921',
       'indoor-revised-review':'60efa9990d3e59be0e07ba0cbd9f4a3f049b86220aa477ffc5ee3979fee16f37'}
def load():
    data={}
    for name,h in pages.items():
        path=root/(name+'.html')
        pinned(path,h)
        d=template(path)[1]
        require(not d['membership'] and d['pin'] not in data,name)
        data[d['pin']]=d
    return data

def receipts(data,files):
    bypin=defaultdict(list)
    decisions={}
    for f in files:
        require(f.stat().st_size<=8000000,'size')
        doc=json.loads(f.read_text('utf-8-sig'),object_pairs_hook=unique)
        pin=doc['pin']
        require(pin in data,'unknown page')
        bypin[pin].append(f)
        decisions.update({k:e['decision'] for k,e in doc['entries'].items()})
    summaries={p:intake(d,bypin[p]) for p,d in data.items()}
    return summaries,decisions

def audit(files):
    data=load()
    summaries,decisions=receipts(data,files)
    m=json.loads(pinned(Path('Reports/six-ready-20261219/manifest.json'),'287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'))
    extra=json.loads(pinned(Path('Reports/indoor-fit-20261219/manifest.json'),'b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab'))
    old=json.loads(pinned(Path('Reports/six-review-716-20261219/audit.json'),'a799a23ac437e6ece157919233193917d2c0403ee4a529e6e9e9bb0211496b83'))
    records={t['key']:t for t in m['records']}
    adds={p+'/'+g['group']:g for g in extra['groups'] for p in g['profiles']}
    queue=[]
    sides={}
    counts=defaultdict(Counter)
    boxes=defaultdict(Counter)
    shared=defaultdict(list)
    for name,d in zip(pages,data.values(),strict=True):
        base=name=='six-review-716'
        require({r['key'] for r in d['rows']}==(records if base else adds).keys(),name)
        for r in d['rows']:
            k=r['key']
            profile,stem=k.split('/')
            require(profile==r['profile'],k)
            if base:
                f=target/records[k]['path']
                side=records[k]['side']
                require(r['role']==side and len(r['gt'])==records[k]['boxes'],k)
            else:
                f=target.parent/'indoor-extra-61b8e9fa31b6'/profile/'images'/(stem+'.jpg')
                require(r['role']=='held' and adds[k]['image']==r['image'] and adds[k]['side']=='dev-train',k)
                side='train'
            require(f.stem==stem and digest(f)==r['image'],k)
            verify(pinned(f.parent.parent/'labels'/(stem+'.txt'),r['label']),r)
            require(sides.setdefault(r['image'],side)==side,k)
            shared[r['image']].append(k)
            decision=decisions.get(k) or 'missing'
            bucket=profile+'/'+side
            counts[bucket][decision]+=1
            boxes[bucket].update(n for n,_ in r['gt'])
            queue.append(dict(key=k,page=name,side=side,decision=decision,router_difference=k in old['errors'],
                              image=r['image'],label=r['label']))
    keys={r['key'] for r in queue}
    require(len(keys)==len(queue)==725 and len(shared)==721 and not keys.intersection(old['excluded']),'coverage')
    require(sum(sum(c.values()) for c in boxes.values())==912 and list(sides.values()).count('valid')==96,'totals')
    queue.sort(key=lambda r:(r['decision']=='ok',not r['router_difference'],r['side']!='valid',r['key']))
    return dict(pages=pages,summary=summaries,counts=counts,boxes=boxes,shared=[v for v in shared.values() if len(v)>1],
                excluded=Counter(old['excluded'].values()),queue=queue,independent_review_verified=False,
                approved_for_deployment=False)
if __name__=='__main__':
    doc=audit(list(map(Path,sys.argv[1:])))
    raw=canonical(doc)
    path=root/('joint-review-'+sha(raw)[:16]+'.json') if sys.argv[1:] else out/'audit.json'
    save(path,raw)
    print(path,sha(raw),doc['counts'],doc['boxes'])

