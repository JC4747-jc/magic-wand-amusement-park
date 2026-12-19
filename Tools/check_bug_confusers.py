from review_bug_confusers import (build,BASE,PAGE,ROOT,OUT,template,save,canonical,digest,intake,
    require,Path,ZipFile,sha,parse,CLASSES)
from tempfile import TemporaryDirectory

def check(folder):
    d,page,archive,doc=build()
    require(page==PAGE.read_bytes() and archive==(OUT/'labels.zip').read_bytes()
            and canonical(doc)==(OUT/'binding.json').read_bytes(),'replay')
    old=template(BASE)[1]
    new=d['rows'][686:]
    require(d['rows'][:686]==old['rows'],'prior rows')
    with ZipFile(OUT/'labels.zip') as z:
        require(z.testzip() is None and len(z.namelist())==len(new)==14,'members')
        for r in new:
            raw=z.read(r['key'].split('/')[1]+'.txt')
            require(sha(raw)==r['annotation'] and parse(raw,CLASSES['bugs'],r['size'])==r['gt'],r['key'])
        require(sum(not r['gt'] for r in new)==6,'empty')
    def receipt(name,pin,rows):
        path=folder/name
        save(path,canonical(dict(pin=pin,entries={r['key']:dict(image=r['image'],label=r['label'],
            decision='ok',note='fixture') for r in rows})))
        return path
    for bad in [receipt('wrong',old['pin'],new),receipt('bad',d['pin'],[dict(new[0],label='bad')])]:
        try:intake(d,[bad])
        except ValueError:continue
        raise ValueError('invalid accepted')
    merged=intake(d,[receipt('prior',old['pin'],old['rows']),receipt('added',d['pin'],new)])['counts']
    require(sum(c['ok'] for c in merged.values())==700,'merge')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),labels=sha(archive),synthetic=True,approved=False,
        kept=686,added=14,negative=6,rejectedFixtures=2,screens={p.name:digest(p) for p in
        [ROOT/f'confuser-qa-{i}.png' for i in range(9)]})))
    print('PASS',digest(OUT/'checks.json'))
if __name__=='__main__':
    with TemporaryDirectory() as folder:check(Path(folder))
