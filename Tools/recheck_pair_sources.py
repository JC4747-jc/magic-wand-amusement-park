"""Compare only the held pair against current development and blind candidates."""
from review_spiders import PAGE,PAIR,ROOT,template,require,digest,Path,json,urlsplit,url2pathname,save,canonical
from check_spider_pair import signature,pinned
from audit_review_sources import audit,aliases
from collect_six_reserve import tokens,guard,folder,out
from zipfile import ZipFile

OUT=Path('Reports/small-bug-bounds-20261218')
def run():
    guard()
    require(digest(PAGE)=='836642da3b8897146496b71b2fa73a6d85af3721809f956df905e7d5448bd1a7','page')
    rows=template(PAGE)[1]['rows']
    manifest=Path('TrainingData/bugs-inat-field-context-20261123-v2.json')
    m,=[x for x in json.loads(pinned(manifest,'47e2c63c98c3d3383d6cc3700ebc95ece55d9f9f34f0c0f5d879f97a5f93d858'))['rows'] if x['key']==PAIR[5:]]
    target=signature(pinned(Path(m['source_path']),m['sha256']))|signature(pinned(Path(m['camera_path']),m['camera_sha256']))
    groups=set()
    audit(groups)
    q=json.loads(pinned(Path('Reports/six-blind-queue-20261218/queue.json'),'ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'))
    new=json.loads(pinned(out/'intake.json','1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8'))
    other=json.loads(pinned(Path('Reports/six-blind-queue-20261218/reserve.json'),'c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11'))
    extra={}
    for x in new['records']:
        profile='plant' if x['boxes'][0][0]==4 else 'room'
        groups.update(tokens(dict(x,key=profile+'/'+x['id'])))
        extra[x['sha256']]=out/profile/'images'/(x['id']+'.jpg')
    for x in other['records']:
        groups.update(tokens(x))
        extra[x['sha256']]=folder/(x['key'].split('/')[1]+'.jpg')
    stats={}
    def compare(name,b):
        d=min((i^j).bit_count() for i in target for j in signature(b))
        require(d>7,(name,d))
        stat=stats.setdefault(name,dict(count=0,minimum=64))
        stat['minimum']=min(stat['minimum'],d)
        stat['count']+=1
    for r in rows:
        if r['key']==PAIR:
            require(r['image']==m['camera_sha256'],PAIR)
            continue
        groups.update(aliases([r['source'],r['image']]))
        compare(r['role'] if r['role'] in ('train','valid') else 'held',pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image']))
    guard()
    own=aliases([m[k] for k in ('author','source_group','photo_page','source_page','camera_sha256','sha256')])|{'id:'+m['key']}
    require(not own.intersection(groups),'source match')
    with ZipFile(ROOT/'six-active-20261218.zip') as z:
        for x in q['mapping']:
            h=x['hash']
            if h in extra:b=pinned(extra.pop(h),h)
            else:
                p,k=x['key'].split('/')
                b=z.read(p+'/test/images/'+k+'.jpg')
                from hashlib import sha256
                require(sha256(b).hexdigest()==h,'old queue')
            compare('queue',b)
    require(not extra and {k:v['count'] for k,v in stats.items()}==dict(train=554,valid=96,held=35,queue=92),'coverage')
    doc=dict(key=PAIR,comparisons=stats,page=digest(PAGE),queue=q['version'],source_matches=0,approved=False)
    save(OUT/'pair.json',canonical(doc))
    print(stats)
if __name__=='__main__':run()
