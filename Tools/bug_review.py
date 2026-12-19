"""Build one local correction queue with locked sources. This is never independent review."""
from collections import Counter
from itertools import combinations
import json,sys,re
from zipfile import ZipFile
from source_boundary794 import (reports,pinned,sha,canonical,require,inventory,
    development,aliases,identities,fingerprints)
from field_coverage import root,decode,unique
from review_spiders import save
from check_spider_pair import signature
from materialize_six_candidates import CLASSES
from bug_source_intake import boundaries,screen
pins={'insect-detail-20261219':'2985cbd7f8c86441a50f090cada4057e6fca3a145fd256d891c7d19f67e67022','bugs-multiple-20261219':'e8965ba30d66065d7fb2c496c5dbda7ad5b7ceca5b5275e43f13364206736ea2','bugs-interior-20261219':'267571dc7ee27acdf75d1c86ec1d9bff626452c88a8faff9ce4d4d551b3e5986','bugs-roach-groups-20261219':'79e4d3e38193f5c4c57ce9b64190f7168e38b35291dddd7741c4c233a2427598'}
name='bugs-review-20261219'
out=reports/name
folder=root/name
old_pin='ce92995bf7fdfdb74b5e1aba35382011ffbdd8b22bfe4644e744718fea0c14e7'
def tags(r):
 a=r["attribution"] if r["attribution"].startswith("(c)") else ""
 return fingerprints(identities(aliases([r['author'],r['page'],r['group'],r['sha256'],r['frame'],r['url'],a])|{'id:'+r['key']}))


def paircheck(items):
    for a,b in combinations(items,2):
        same=a['group']==b['group']
        require(same==(a['page']==b['page'])==bool(tags(a)&tags(b)),(a['key'],b['key']))

def audit():
    require(CLASSES['bugs']==['Cockroach','Spider'],'class order')
    prior=json.loads(pinned(root/'tiny-invertebrates-20261219/acquisition.json',old_pin))['records']
    queues,_,bt,_=inventory()
    dev,_=development()
    require(len(dev)==794 and len(bt)==110,'refresh boundaries')
    seen,ids,known=boundaries()
    keys=[k for k in dev if k.startswith('bugs/')]
    require(len(keys)==len(known)==228,'known images')
    output=[]
    for batch,pin in pins.items():
        d=json.loads(pinned(reports/batch/'binding.json',pin),object_pairs_hook=unique)
        require(d['classes']==CLASSES['bugs'] and d['split'] is None and
                d['training_approved'] is False and d['independent_review_verified'] is False,batch)
        labels=reports/batch/'labels.zip'
        pinned(labels,d['labels'])
        members=[]
        with ZipFile(labels) as z:
            for r in d['records']:
                k=r['key']
                require(re.fullmatch(r'(?:inat-photo|commons)-[0-9]+',k) and screen(r,seen,ids) and not tags(r)&seen,k)
                old=[t for t in prior if t['group']==r['group']]
                link='duplicate' if any(t['sha256']==r['sha256'] for t in old) else 'author' if old else None
                sig=set()
                for sub,key in [('','sha256'),('frames','frame')]:
                    sig.update(signature(pinned(root/batch/sub/(k+'.jpg'),r[key])))
                near=[(d,key) for key,old_sig in zip(keys,known,strict=True)
                      if (d:=min((a^b).bit_count() for a in old_sig for b in sig))<=7]
                require(not near or (k=='inat-photo-650550391' and r['status']=='hold'
                        and near==[(6,'bugs/inat-photo-454174452')]),(k,near))
                keys.append(k)
                known.append(sig)
                if r['status']=='pending-review':
                    require(not link,k)
                    member='bugs/labels/'+k+'.txt'
                    members.append(member)
                    b=z.read(member)
                    require(sha(b)==r['label'],k)
                    truth=decode(b,'bugs',(640,480))
                    for row,(c,box) in zip(truth,r['gt'],strict=True):
                        require(row[0]==c and all(abs(a-b)<.00001 for a,b in zip(row[1:],box,strict=True)),k)
                        validate_box([c,box],r['content'])
                    kind='multi' if len(truth)>1 else 'single' if truth else 'negative'
                else:
                    require(r['status']=='hold' and 'gt' not in r and 'label' not in r,k)
                    kind='hold'
                output.append(dict(r,batch=batch,prior=link,kind=kind,near=near))
            require(sorted(members)==sorted(z.namelist()),batch)
    paircheck(output)
    for k in ('key','frame','sha256'):
        require(len({r[k] for r in output})==len(output)==50,k)
    keep=[r for r in output if r['kind']!='hold']
    counts=Counter(r['kind'] for r in output)
    classes=Counter(c for r in keep for c,b in r['gt'])
    require(counts==dict(hold=23,negative=2,multi=6,single=19) and classes==dict(Spider=15,Cockroach=18),'counts')
    require(Counter(r['prior'] for r in output if r['prior'])==dict(duplicate=2,author=1),'old')
    output.sort(key=lambda r:(['multi','single','negative','hold'].index(r['kind']),r['group'],r['key']))
    return dict(batches=pins,old=old_pin,dev=sha(canonical(sorted((k,v[0],v[1]) for k,v in dev.items()))),
                queues=[sha(canonical(q)) for q in queues],count=counts,classes=classes,
                groups=len({r['group'] for r in output}),pending_groups=len({r['group'] for r in keep}),
                split=None,training_approved=False,independent_review_verified=False,records=output)

def validate_box(row,area):
    c,(x,y,X,Y)=row
    l,t,r,b=area
    require(c in CLASSES['bugs'] and all(type(v)==int for v in [x,y,X,Y]) and l<=x<X<=r and t<=y<Y<=b,'box bounds')

def validate(doc,bundle):
    require(set(doc)=={'source','edits'} and doc['source']==sha(canonical(bundle)),'source')
    entries={r['key']:r for r in bundle['records']}
    require(type(doc['edits']) is dict and doc['edits'],'empty edits')
    for key,e in doc['edits'].items():
        row=entries[key]
        require(set(e)=={'action','boxes','note'} and type(e['note']) is str and len(e['note'])<=500,key)
        a=e['action']
        require(a in ('keep','revise','hold','negative') and (not row['prior'] or a=='hold'),key)
        require(a!='keep' or row['kind']!='hold' and e['boxes']==row['gt'],key)
        require(a=='keep' or e['note'].strip(),key)
        require(type(e['boxes']) is list and (a=='keep' or (a=='revise')==bool(e['boxes'])),key)
        for box in e['boxes']:validate_box(box,row['content'])
        require(len(set(map(str,e['boxes'])))==len(e['boxes']),key)
    return len(doc['edits'])

def package(doc,bundle):
    """Only explicitly reviewed items, retaining group keys and original label provenance."""
    from zipfile import ZipInfo
    from io import BytesIO
    validate(doc,bundle)
    stream=BytesIO()
    records=[]
    with ZipFile(stream,'w') as z:
        for r in bundle['records']:
            k=r['key']
            if k not in doc['edits']:continue
            e=doc['edits'][k]
            record=dict(key=k,batch=r['batch'],frame=r['frame'],group=r['group'],
                        source_label=r.get('label'),decision=e)
            records.append(record)
            if e['action']=='hold':continue
            lines=[]
            for c,(x,y,X,Y) in e['boxes']:
                values=((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480)
                lines.append(str(CLASSES['bugs'].index(c))+' '+' '.join(f'{n:.9f}' for n in values)+'\n')
            raw=''.join(lines).encode()
            if e['action']=='keep':require(sha(raw)==r['label'],k)
            for decoded,(c,box) in zip(decode(raw,'bugs',(640,480)),e['boxes'],strict=True):
                require(decoded[0]==c and all(abs(u-v)<.00001 for u,v in zip(decoded[1:],box,strict=True)),k)
            record['label']=sha(raw)
            z.writestr(ZipInfo('bugs/labels/'+k+'.txt'),raw)
        z.writestr(ZipInfo('manifest.json'),canonical(dict(source=doc['source'],records=records,
            classes=CLASSES['bugs'],split=None,training_approved=False,independent_review_verified=False)))
    return stream.getvalue()

if __name__=='__main__':
    from pathlib import Path
    data=audit()
    body=canonical(data)
    save(out/'queue.json',body)
    if len(sys.argv) in (2,3):
        doc=json.loads(Path(sys.argv[1]).read_bytes(),object_pairs_hook=unique)
        print('development edits only',validate(doc,data))
        if len(sys.argv)==3:
            require(sys.argv[2]=='--pack','expected --pack')
            blob=package(doc,data)
            path=folder/('development-'+sha(blob)[:16]+'.zip')
            save(path,blob)
            print(path,sha(blob))
    else:
        payload=json.dumps(dict(source=sha(body),items=data['records']),ensure_ascii=False).replace('<',r'\u003c')
        html=Path('Tools/bug_review.html').read_text(encoding='utf8').replace('/*DATA*/null',payload)
        folder.mkdir(exist_ok=True)
        (folder/'review.html').write_text(html,encoding='utf8')
        print(sha(body),data['count'],data['classes'])

