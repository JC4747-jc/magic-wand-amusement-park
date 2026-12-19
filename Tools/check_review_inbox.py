"""Validate any subset of the three returns from pinned metadata only. Never approve."""
import argparse,json
from pathlib import Path
from check_blind_return import check,unique,require
from picf_inventory import queues,reports,read,sha

batches={
 'blind-review.json':('six-blind-queue-20261218',92),
 'field-blind-review.json':('field-groups-20261219',12),
 'room-extra-blind-review.json':('sofa-field-20261219',6)}

def metadata():
    catalog=read(reports/'six-644-20261218/catalog.json',1024**2)
    require(sha(catalog)=='dadee74823f58716bf2422c37b2635974177d4610e786892c99c47456e29e398','catalog')
    names=json.loads(catalog)['profiles']
    result={}
    seen=set()
    for filename,(folder,n) in batches.items():
        raw=read(reports/folder/'queue.json',1024**2)
        require(sha(raw)==queues[folder],folder)
        q=json.loads(raw)
        require(not q['approved'] and len(q['mapping'])==n,folder)
        for r in q['mapping']:
            p=r['key'].split('/')[0]
            require(r['hash'] not in seen and q.get('names',names)[p]==names[p],folder)
            seen.add(r['hash'])
        result[filename]=q
    return names,result

def validate(raw,q,names):
    require(len(raw)<=2000000,'size')
    d=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
    require(type(d)==dict and set(d)=={'reviewer','answers','version'} and type(d['answers'])==dict,'schema')
    for a in d['answers'].values():
        require(type(a)==dict and set(a)=={'status','boxes'} and type(a['boxes'])==list,'fields')
        require(all(type(b)==list and len(b)==5 for b in a['boxes']),'box format')
    return check(d,q,names)

def inspect(folder):
    require(folder.is_dir(),'missing inbox directory')
    names,meta=metadata()
    result={}
    for filename,q in meta.items():
        f=folder/filename
        status=dict(expected=len(q['mapping']),approved=False,state='missing')
        if f.exists():
            try:
                raw=read(f,2000000)
                checked=validate(raw,q,names)
                status.update(state='format_checked_only',counts=checked['counts'],sha256=sha(raw))
            except (ValueError,TypeError,KeyError,OSError,RecursionError):
                status.update(state='invalid')
        result[filename]=status
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    entries=inspect(parser.parse_args().folder)
    print(json.dumps(entries,sort_keys=True,indent=2))
    states={v['state'] for v in entries.values()}
    raise SystemExit(2 if 'invalid' in states else 1 if 'missing' in states else 0)

