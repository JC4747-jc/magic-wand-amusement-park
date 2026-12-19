"""Screen new sources for supplemental couch labels; never add them to blind review automatically."""
from sofa_field import sources,root,Path,json,pinned,require,collect_batch,sys
from label_tree_detail import quarantine,tags
dest=root/'sofa-detail-20261219'
ids=[14843302,26404592,30025972,131581484,36647819,53325357,198848151,97856261,168615958,68925543,132383545,79485214]

def collect(fetch=False):
    found,seen,skip=sources()
    registered,blind=quarantine()
    seen.update(registered)
    for name,h in [('sofa-field-20261219','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'),
                   ('chair-back-20261219','bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669'),
                   ('dining-perspective-20261219','3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9'),
                   ('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'),
                   ('bronze-detail-20261219','8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a')]:
        for r in json.loads(pinned(Path('Reports')/name/'binding.json',h))['records']:
            seen.update(tags(r['source']))
    for i in ids:
        keys=tags(found[i])
        require(not keys&seen and found[i]['profile']=='room',i)
        seen.update(keys)
    return collect_batch(dest,ids,(found,seen,skip|blind),fetch)
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
