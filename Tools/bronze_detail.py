"""Limited supplemental selection. Reuse prior Commons category evidence."""
from bronze_field import candidates,root,Path,json,pinned,require,sys
from sofa_field import collect_batch
from label_sofa_field import tags
from label_tree_detail import quarantine
dest=root/'bronze-detail-20261219'
ids=[158488281,166227584,122568308,2388593,13577587,148160609,46140081]

def collect(fetch=False):
    seen,blind=quarantine()
    for name,pin in [('sofa-field-20261219','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'),
                     ('chair-back-20261219','bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669'),
                     ('dining-perspective-20261219','3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9'),
                     ('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc')]:
        for t in json.loads(pinned(Path('Reports')/name/'binding.json',pin))['records']:
            seen.update(tags(t['source']))
    found={}
    for r,previous,skip in candidates():
        i=r['id']
        if i in ids:
            keys=tags(r)
            require(not keys&seen and r['category'].startswith('Bronze statues of ') and
                    r['url'].lower().endswith(('.jpg','.jpeg')),i)
            seen.update(keys)
            blind.update(skip)
            found[i]=r
    require(set(found)==set(ids),'source coverage')
    return collect_batch(dest,ids,(found,seen,blind),fetch)

if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
