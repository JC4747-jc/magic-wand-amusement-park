"""Recheck both batches including exclusions, simulate malformed returns and split conflicts."""
from review_linked import (build,BASE,template,digest,save,canonical,require,Path,intake,OUT,
    PAGE,ROOT,lock,reserved_sources)
from tempfile import TemporaryDirectory

def check(folder):
    d,page,doc=build()
    require(page==PAGE.read_bytes() and canonical(doc)==(OUT/'groups.json').read_bytes(),'replay')
    old=template(BASE)[1]
    require(template(PAGE)[1]==d and d['rows'][:701]==old['rows'],'data')
    _,known=reserved_sources()
    added=d['rows'][701:]
    a,b=[r for r in added if r['paired']]
    require(a['image']==b['image'] and a['label']!=b['label'] and a['group']==b['group'],'same photo')
    def rejected(fn):
        try:fn()
        except ValueError:return
        raise ValueError('accepted invalid input')
    def fixture(name,pin,rows):
        p=folder/name
        save(p,canonical(dict(pin=pin,entries={r['key']:dict(image=r['image'],label=r['label'],
            decision='unsure',note='fixture') for r in rows})))
        return p
    for p in [fixture('old',old['pin'],added),fixture('swapped',d['pin'],[dict(a,label=b['label'])])]:
        rejected(lambda:intake(d,[p]))
    result=intake(d,[fixture('legacy',old['pin'],old['rows']),fixture('more',d['pin'],added)])
    require(sum(c['unsure'] for c in result['counts'].values())==713,'migration')
    split=dict(doc['assignment'])
    split[a['key']]=split[b['key']]='train'
    lock(doc['groups'],split)
    split[b['key']]='valid'
    rejected(lambda:lock(doc['groups'],split))
    del split[b['key']]
    rejected(lambda:lock(doc['groups'],split))
    require(set(doc['assignment'].values())=={'held'},'eligibility')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),groups=digest(OUT/'groups.json'),approved=False,
        synthetic=True,reserved=len(known),retained=701,added=12,photos=11,boxes=sum(len(r['gt']) for r in added),
        rejectedFixtures=4,screens={p:digest(ROOT/('linked-'+p+'.png')) for p in ['room','plant']})))
    print('PASS',digest(OUT/'checks.json'))
if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))
