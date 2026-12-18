"""Offline change-isolation test with temporary synthetic receipts."""
from review_spiders import (build,intake,BASE,PAGE,ROOT,OUT,SHADOW,PAIR,template,require,
    digest,canonical,save,Path,migrate)
from tempfile import TemporaryDirectory

def check(folder):
    d,page,report=build()
    require(page==PAGE.read_bytes(),'content')
    old=template(BASE)[1]
    def receipt(name,pin,rows):
        path=folder/name
        save(path,canonical(dict(pin=pin,entries={r['key']:dict(image=r['image'],label=r['label'],
            decision='ok',note='synthetic') for r in rows})))
        return path
    src=receipt('prior',old['pin'],old['rows'])
    dst=folder/'migrated'
    focus=[r for r in d['rows'] if r['key'] in {SHADOW,PAIR}]
    for stale in [src,receipt('wrong',old['pin'],focus),receipt('bad',d['pin'],[dict(focus[0],label='x')])]:
        try:intake(d,[stale])
        except ValueError:continue
        raise ValueError('stale accepted')
    before={r['key']:r for r in old['rows']}
    for r in d['rows']:
        if r['key']==PAIR:continue
        prev=before.pop(r['key'])
        require(all(r[k]==prev[k] for k in prev if k!='label'),r['key'])
        require(prev['label']==(r['annotation'] if r['key']==SHADOW else r['label']),r['key'])
    require(not before,'omitted')
    counts=migrate(src,dst,d)['counts']
    require(sum(c['ok'] for c in counts.values())==684,'carry')
    combined=intake(d,[dst,receipt('new',d['pin'],focus)])['counts']
    require(sum(c['ok'] for c in combined.values())==686,'merge')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),synthetic=True,approved=False,kept=684,
        rejected=3,unchanged_annotations=685,previews=[digest(ROOT/f'spider-review-{i}.png') for i in range(2)])))
    print('PASS',digest(OUT/'checks.json'))

if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))
