import sys
from tree_detail import sources,root,ids
from label_tree_detail import quarantine,tags
from source_boundary794 import development,inventory,identities,fingerprints
from bug_review import tags as bugtags
import json
from pathlib import Path
from sofa_field import collect_batch
folder=root/'tree-meadow-20261219'
selected=[107561365,149404698,48566841,53887225,58891982,21214267,28146590,52366499,53741821,52871594,48782833,201811246]
pool=sources()[0]
seen,blind=quarantine()
dev,_=development()
used=set.union(*(v[2] for v in dev.values()))
for v in inventory()[2].values():used.update(fingerprints(identities(v)))
for r in json.loads(Path('Reports/bugs-review-20261219/queue.json').read_bytes())['records']:used.update(bugtags(r))
for i in ids:seen.update(tags(pool[i]))
def eligible(i):
 s=pool[i]
 return s['profile']=='tree' and not seen&tags(s) and not used&fingerprints(identities(tags(s))) and i!=52169827

def acquire(fetch=False):
    local=set()
    for i in selected:
        keys=tags(pool[i])
        if not eligible(i) or keys&local:raise ValueError(i)
        local.update(keys)
    folder.mkdir(exist_ok=True)
    return collect_batch(folder,selected,(pool,seen,blind),fetch)

if __name__=='__main__':
    print(len(acquire(sys.argv[1:]==['--fetch'])))

