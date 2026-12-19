"""Collect bedroom context with checked source identities, one thumbnail at a time."""
import sys
from edge_chair import history,identities,Path,pinned,json,tags
from sofa_field import sources,collect_batch,root,require
from tree_meadow import used,fingerprints,identities as normalize
from legacy45 import read
folder=root/'indoor-mix-20261219'
prior={
 'edge-chair':'3c5511627f9e23ccc052c04d692c1520c2379581c12c76cb0b7d7d3ee9bc4788',
 'tree-meadow':'971a11394c06df54c568432857ed93052e13fe1efefa7e0c098a1f7d1bc93200',
 'statue-garden':'d3f797adf281c39d26b474158452f764134860e5a70896ddb629ab90b0c01337',
 'bronze-animals':'80c445a5fb9071b0f0d8bcf71696e7477c8ec7029011c9699cc1fcef65a7501e'}
ids=[53252821,129095608,30847754,89573326,109734763,197057319,15696659,37788135,64265394,74088171,110357068,37110448]

def acquire(fetch=False):
    seen,skip=history()
    old=list(read({}).values())
    for b,h in prior.items():
        old.extend(json.loads(pinned(Path('Reports')/(b+'-20261219')/'binding.json',h))['records'])
    for r in old:
        s=r['source']
        seen.update(identities(s) if 'account' in s else tags(s))
        skip.add(r['sha256'])
    found=sources(additional=('double beds','bedrooms','bunk beds','breakfast nooks'))[0]
    blocked=used|fingerprints(normalize(seen))
    for i in ids:
        keys=fingerprints(normalize(tags(found[i])))
        require(not keys&blocked,i)
        blocked.update(keys)
    folder.mkdir(exist_ok=True)
    return collect_batch(folder,ids,(found,seen,skip),fetch)

if __name__=='__main__':
    print(len(acquire(sys.argv[1:]==['--fetch'])))

