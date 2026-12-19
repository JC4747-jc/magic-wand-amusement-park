"""Recheck all linked batches including exclusions, simulate malformed returns and split conflicts."""
from review_context import (build,BASE,template,digest,save,canonical,require,Path,intake,OUT,
    PAGE,ROOT,guard_split,reserved_sources)
from tempfile import TemporaryDirectory

def check(folder):
    d,page,doc=build()
    require(page==PAGE.read_bytes() and canonical(doc)==(OUT/'groups.json').read_bytes(),'replay')
    old=template(BASE)[1]
    require(template(PAGE)[1]==d and d['rows'][:721]==old['rows'],'data')
    _,known=reserved_sources()
    added=d['rows'][721:]
    a,b,c,e=[r for r in old['rows'][713:] if r['paired']]
    require(c['group']==e['group']!=a['group'] and c['label']!=e['label'] and c['image']==e['image'],'office pair')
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
    require(sum(c['unsure'] for c in result['counts'].values())==728,'migration')
    split=dict(doc['splits'])
    split[a['key']]=split[b['key']]='train'
    guard_split(doc,split)
    split[b['key']]='valid'
    rejected(lambda:guard_split(doc,split))
    del split[b['key']]
    rejected(lambda:guard_split(doc,split))
    alias='plant/held-10191718'
    seat='room/occlusion-10192288'
    require([alias,seat] in doc['components'] and seat in doc['trainRoles'],'cross-profile')
    rejected(lambda:guard_split(doc,{**doc['splits'],alias:'valid'}))
    rejected(lambda:guard_split(doc,{**doc['splits'],alias:'valid',seat:'train'}))
    rejected(lambda:guard_split(doc,{**doc['splits'],e['key']:'valid'}))
    require(len(known)==843 and sum(len(r['gt']) for r in added)==10,'coverage')
    require(len(d['edgeQueue'])==9 and alias not in d['edgeQueue'],'edge filter')
    require(set(doc['assignment'].values())=={'held'},'eligibility')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),groups=digest(OUT/'groups.json'),approved=False,
        synthetic=True,reserved=len(known),retained=721,added=7,photos=7,boxes=sum(len(r['gt']) for r in added),
        rejectedFixtures=7,screens={p:digest(ROOT/('review-'+p+'.png')) for p in ['context','crop9']})))
    print('PASS',digest(OUT/'checks.json'))
if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))




