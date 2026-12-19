"""Temporary receipt fixtures, never used as review evidence."""
from review_bug_extremities import BASE,PAGE,ROOT,OUT,template,digest,intake,Path,save,canonical,require,build
from tempfile import TemporaryDirectory

def check(folder):
    d,page,label,doc=build()
    require(PAGE.read_bytes()==page and template(PAGE)[1]==d,'replay')
    require((OUT/'audit.json').read_bytes()==canonical(doc),'audit')
    require((OUT/'inat-photo-728420970.candidate.txt').read_bytes()==label,'label')
    old=template(BASE)[1]
    require(old['rows']==d['rows'][:-1],'prior rows')
    def sample(name,pin,rows):
        p=folder/name
        save(p,canonical(dict(pin=pin,entries={r['key']:dict(decision='unsure',note='fixture',
            image=r['image'],label=r['label']) for r in rows})))
        return p
    new=d['rows'][-1]
    for bad in [sample('wrong',old['pin'],[new]),sample('changed',d['pin'],[dict(new,label='bad')])]:
        try:intake(d,[bad])
        except ValueError:continue
        raise ValueError('stale accepted')
    counts=intake(d,[sample('prior',old['pin'],old['rows']),sample('new',d['pin'],[new])])['counts']
    require(sum(c['unsure'] for c in counts.values())==701,'merge')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),prior=digest(BASE),screen=digest(ROOT/'extremities-701.png'),
        approved=False,synthetic=True,kept=700,added=1,rejectedFixtures=2)))
    print('PASS',digest(OUT/'checks.json'))

if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))
