"""Inventory development coverage and blind metadata, with no blind image access."""
from review_seat import build,PAGE,Path,pinned,json,require,save,canonical,CLASSES,digest
from label_room_couch import grouped
from collections import Counter
dst=Path('Reports/six-win-compare-seat-20261219-1')
qpin='ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'
q=json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),qpin))
d,page,doc=build()
require(PAGE.read_bytes()==page and not q['approved'],'review')
rows=d['rows']
blind={r['hash'] for r in q['mapping']}
require(len(blind)==len(q['mapping'])==92 and not blind.intersection(r['image'] for r in rows),'hash overlap')
require(Counter(r['key'].split('/')[0] for r in q['mapping'])==q['counts'],'blind counts')
sources=grouped(rows)
require(not sources['trainValidHits'],'source intersection')
profiles={}
for profile,names in CLASSES.items():
    pool=[r for r in rows if r['profile']==profile]
    by_split=dict(Counter(r['split'] for r in pool))
    classes={}
    for name in names:
        classes[name]={}
        for split in ('train','valid'):
            frames=[r for r in pool if r['split']==split]
            boxes=[(r,box) for r in frames for c,box in r['gt'] if c==name]
            small=edge=0
            for r,(x,y,X,Y) in boxes:
                w,h=r['size']
                small+=int(min(X-x,Y-y)*640/max(w,h)<32)
                edge+=int(min(x,y,w-X,h-Y)<=1)
            classes[name][split]=dict(sourceGroups=sources['classGroups'][profile+'/'+split][name],
                boxes=len(boxes),shortSideUnder32At640=small,touchesEdge=edge)
    profiles[profile]=dict(rows=by_split,blindPending=q['counts'][profile],classes=classes)
    print(profile,[(k,v['valid']['boxes'],v['valid']['shortSideUnder32At640'],v['valid']['touchesEdge']) for k,v in classes.items()])
save(dst/'coverage.json',canonical(dict(page=digest(PAGE),queue=qpin,approved=False,
    sourceComponents=sources['sourceComponents'],trainValidAliasHits=0,blindExactHashHits=0,profiles=profiles)))

