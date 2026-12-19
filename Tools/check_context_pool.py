"""Geometry-only triage. Neither approvals nor split reassignment."""
from review_seat import build,PAGE,require,canonical,save,digest
from collect_small_context import out
from audit_review_sources import aliases
from collections import defaultdict,Counter

def audit():
    d,page,doc=build()
    require(PAGE.read_bytes()==page and doc['page']=='290acd60a3669bbe31f0eaeb19d70e04f6f9ce350922f0657e132dbe0c46e20f','page')
    groups={}
    index=defaultdict(set)
    for r in d['rows']:
        tokens=aliases([r['source']])|{'sha:'+r['image']}
        require(len(tokens)>1,r['key'])
        groups[r['key']]=tokens
        for token in tokens:index[token].add(r['key'])
    rows={r['key']:r for r in d['rows']}
    edge=[]
    small=Counter()
    for k,r in rows.items():
        if r['split'] in ('train','valid'):continue
        w,h=r['size']
        if r['profile'] in ('bugs','tree','pet'):
            small[r['profile']]+=sum(min(X-x,Y-y)*640<32*max(w,h) for c,(x,y,X,Y) in r['gt'])
        if r['profile']!='plant':continue
        hit=[i for i,(_, (x,y,X,Y)) in enumerate(r['gt']) if min(x,y,w-X,h-Y)<=1]
        if not hit:continue
        group={k}
        todo=[k]
        while todo:
            for token in groups[todo.pop()]:
                more=index[token]-group
                group.update(more)
                todo.extend(more)
        sides={rows[i]['split'] for i in group}
        reason=('train-related' if 'train' in sides or any(rows[i]['role']=='train' for i in group)
                else 'partial' if r['role']=='target' else 'needs-review')
        edge.append(dict(key=k,edgeIndices=hit,component=sorted(group),roles=sorted(sides),status=reason))
    require(len(edge)==16 and sum(small.values())==0,'input')
    save(out/'pool.json',canonical(dict(page=digest(PAGE),approved=False,plant=edge,small=small)))
    print(Counter(x['status'] for x in edge),small,[(x['key'],x['component']) for x in edge if len(x['component'])>1])
if __name__=='__main__':audit()
