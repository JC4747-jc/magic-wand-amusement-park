from review_tiny_bounds import (BASE,PAGE,OUT,ROOT,build,template,save,canonical,digest,intake,
    migrate,require,Path,EDIT)
from tempfile import TemporaryDirectory

def check(folder):
    d,page,doc=build()
    require(page==PAGE.read_bytes(),'page')
    old=template(BASE)[1]
    changed=[]
    for x,y in zip(d['rows'],old['rows'],strict=True):
        if x['key'] in EDIT:
            require(x['before']==y['gt'] and x['image']==y['image'] and x['split']==y['split']=='train',x['key'])
            changed.append(x)
        else:require(x==y,x['key'])
    def receipt(name,pin,rows):
        path=folder/name
        save(path,canonical(dict(pin=pin,entries={r['key']:dict(image=r['image'],label=r['label'],
            decision='ok',note='fixture') for r in rows})))
        return path
    src=receipt('prior',old['pin'],old['rows'])
    dst=folder/'migrated'
    for stale in [src,receipt('wrong',old['pin'],changed),receipt('bad',d['pin'],[dict(changed[0],label='bad')])]:
        try:intake(d,[stale])
        except ValueError:continue
        raise ValueError('stale accepted')
    counts=migrate(src,dst,d)['counts']
    require(sum(c['ok'] for c in counts.values())==683,'carry')
    merged=intake(d,[dst,receipt('new',d['pin'],changed)])['counts']
    require(sum(c['ok'] for c in merged.values())==686,'merge')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),synthetic=True,approved=False,kept=683,
        rejected=3,screens={p.name:digest(p) for p in [ROOT/f'tiny-{i}-{mode}.png'
        for i in range(3) for mode in ['gt','before']]})))
    print('PASS',digest(OUT/'checks.json'))
if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))
