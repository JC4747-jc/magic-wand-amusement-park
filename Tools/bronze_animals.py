"""Bounded extra Commons animal sculpture photos for annotation only."""
from statue_garden import sources,root,tags,identities,fingerprints,pinned,require,json,Path,collect_batch
import sys
folder=root/'bronze-animals-20261219'
garden='d3f797adf281c39d26b474158452f764134860e5a70896ddb629ab90b0c01337'
ids=[33523352,149027775,5213930,16288035,26516959,32713272,37813549,45068313,61469529,11230901,35142238,49622869]

def acquire(fetch=False):
    from legacy45 import read
    from wood_collect import identities as oi_tags
    pool,excluded,skip=sources()
    local=set()
    for r in read({}).values():
        s=r['source']
        prior=oi_tags(s) if 'account' in s else tags(s)
        excluded.update(prior)
        local.update(fingerprints(identities(prior)))
        skip.add(r['sha256'])
    for r in json.loads(pinned(Path('Reports/statue-garden-20261219/binding.json'),garden))['records']:
        excluded.update(tags(r['source']))
        local.update(fingerprints(identities(tags(r['source']))))
        skip.add(r['sha256'])
    for i in ids:
        s=pool[i]
        keys=fingerprints(identities(tags(s)))
        require(s['category'].startswith('Bronze') and not keys&local and not tags(s)&excluded,i)
        local.update(keys)
    folder.mkdir(exist_ok=True)
    return collect_batch(folder,ids,(pool,excluded,skip),fetch)

if __name__=='__main__':
    print(len(acquire(sys.argv[1:]==['--fetch'])))

