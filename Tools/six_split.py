"""Propose source-bound development splits only. Never promote a review decision."""
from six_inventory import (PAGE, OUT, report, pinned, template, components, guard_split,
    require, sha, save, canonical, Path, json, Counter, ZipFile, BytesIO, ZipInfo, verify,
    url2pathname, urlsplit, guard)
from PIL import Image

dest=Path('Reports/six-split-20261219')
pin='0d6808e0d38a12cd28aae690254dcab367fae04a83bc33297ffda91bc663fd75'
pet='pet/e224f21344205091'
# Numeric IDs refer to the sorted empty-label list for this pinned inventory only.
detail={59:'bed and bedding',66:'reader and dark chairs',83:'cut flowers in vases',
        84:'living room vase',85:'fruit dish',106:'wooden animal carving'}
categories=[(21,'invertebrate confusers'),(25,'apparatus'),(48,'non-target context'),
            (68,'no clear cat/dog'),(85,'no clear potted plant'),(90,'non-target furniture'),
            (113,'no clear human statue or bronze beast'),(128,'no distinct whole tree')]

def rule(r):
    if r['key']==pet:return 'excluded','uncertain foreground animal'
    if r['key']=='room/601f47f5b112ecf9':return 'excluded','table scope unresolved'
    if r['split'] in ('train','valid'):return r['split'],'existing'
    if r['role'] in ('partial','target'):return 'excluded','partial annotations'
    if r['role'] in ('full','dining','dense'):return 'excluded','diagnostic furniture'
    if r['role']=='pair':return 'excluded','overlap pending'
    if r['key']=='bugs/inat-photo-615491416':return 'excluded','historical validation observer'
    require(r['role'] in ('train','added','edge','linked','longlegs','confuser'),r['key'])
    return 'train','historical train' if r['role']=='train' else 'new proposal'

def validate(doc,rows,a):
    guard_split(doc,a)
    for k,r in rows.items():
        require(a[k]==rule(r)[0],k)
    require(len({r['image'] for k,r in rows.items() if a[k]=='valid'})==96,'valid')

def main():
    guard()
    inv=json.loads(pinned(report/'index.json',pin))
    pins=inv['pins']
    pinned(PAGE,pins['page'])
    doc=json.loads(pinned(OUT/'groups.json',pins['groups']))
    rows={r['key']:r for r in template(PAGE)[1]['rows']}
    require(doc['components']==components(list(rows.values())) and doc['page']==pins['page'],'groups')
    blind={x['hash'] for x in json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),pins['blind']))['mapping']}
    require(len(blind)==92 and not blind.intersection(r['image'] for r in rows.values()),'blind')
    a={k:rule(r)[0] for k,r in rows.items()}
    validate(doc,rows,a)
    failed=[]
    for key,side in [(pet,'train'),('room/601f47f5b112ecf9','train'),('bugs/inat-photo-615491416','train'),
                     ('plant/held-40962447','train'),('tree/probe-118840747','train'),
                     ('plant/f7e5307116d5c3a7','valid'),('tree/commons-34656434','train')]:
        require(a[key]!=side,key)
        try:validate(doc,rows,{**a,key:side})
        except (AssertionError,ValueError,RuntimeError,SystemExit) as e:failed.append([key,str(e)[:120]])
        else:raise AssertionError(key)
    negatives=[]
    records=[]
    buf=BytesIO()
    with ZipFile(BytesIO(pinned(report/'labels.zip',inv['labels']))) as src,ZipFile(buf,'w') as out:
        for i,t in enumerate(inv['records']):
            if i%32==0:guard()
            k=t['key']
            r=rows[k]
            side,reason=rule(r)
            require(t['image']==r['image'] and t['split']==r['split'],k)
            raw=src.read(t['member'])
            require(sha(raw)==t['sha256'] and bool(raw)==bool(r['gt']),k)
            verify(raw,r)
            if not raw:
                n=len(negatives)
                b=pinned(Path(url2pathname(urlsplit(r['url']).path)),t['image'])
                with Image.open(BytesIO(b)) as im:im.load()
                negatives.append(dict(id=n,key=k,image=t['image'],side=side,
                    scope=next(s for end,s in categories if n<=end),enlargement=detail.get(n)))
            name=None
            if side!='excluded':
                name=r['profile']+'/labels/'+side+'/'+k.split('/')[1]+'.txt'
                out.writestr(ZipInfo(name),raw)
            records.append(dict(key=k,side=side,reason=reason,group=t['sourceGroup'],image=t['image'],
                                label=t['sha256'],member=name,boxes=t['boxes'],previous=t['status']))
    require([x['key'] for x in negatives]==sorted(k for k,r in rows.items() if not r['gt']) and len(negatives)==129,'empty')
    with ZipFile(BytesIO(buf.getvalue())) as z:
        require(not z.testzip() and len(set(z.namelist()))==sum(s!='excluded' for s in a.values()),'archive')
        for x in records:
            if x['member']:require(sha(z.read(x['member']))==x['label'],x['key'])
    counts=Counter(a.values())
    reasons=Counter(x['reason'] for x in records)
    summary=dict(approved=False,inventory=pin,labels=sha(buf.getvalue()),counts=counts,reasons=reasons,
        boxes={s:sum(x['boxes'] for x in records if x['side']==s) for s in counts},
        negativeTests=failed,empty=Counter(x['side'] for x in negatives))
    print(summary)
    for name,data in [('candidate-labels.zip',buf.getvalue()),('negative-screen.json',canonical(negatives)),
                      ('proposal.json',canonical(dict(approved=False,inventory=pin,records=records))),
                      ('checks.json',canonical(summary))]:
        save(dest/name,data)
if __name__=='__main__':main()
