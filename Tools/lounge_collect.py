"""Screen new sources for supplemental couch labels; never add them to blind review automatically."""
from sofa_field import sources,root,Path,json,pinned,require,collect_batch,sys
from label_tree_detail import quarantine,tags
dest=root/'lounge-20261219'
ids=[6819962,25266301,39268571,8770146,81661971,78836084,83777134,25500681,37373874,70238355,121494099,25121495,34596349,26693790]

def collect(fetch=False):
    found,seen,skip=sources()
    registered,blind=quarantine()
    seen.update(registered)
    for name,h in [('office-20261219','21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945'),
                   ('sofa-detail-20261219','0111c87817cae4ae165dd39e9ada6adaf22e64eb018888ada57dccf402d0fb5f'),
                   ('sofa-field-20261219','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'),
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


