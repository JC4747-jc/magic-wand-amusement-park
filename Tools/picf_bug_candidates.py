"""Join development annotations without inventing a review result or changing the old split."""
from collections import Counter, defaultdict
from io import BytesIO
from zipfile import ZipFile, ZipInfo
import json
from bug_review import audit, tags, package, validate, sha, canonical, require, root, reports, save
from source_boundary794 import development, inventory, matches, identities, fingerprints, pinned
from recover_bug_holds import source, dest
from field_coverage import decode

out=reports/'picf828-20261219'
pins={'proposals.json':'7bb7438c6b5c4b824391d3df0c6914f71221e91026507ad85bdf540e9f95c16b',
      'labels.zip':'e244e89520e68fb1eaabfcf6c3cccf38ee4146235a95216a6d0492f1f70afd90'}

def collect():
    q=audit()
    require(sha(canonical(q))==source,'queue changed')
    doc=json.loads(pinned(dest/'proposals.json',pins['proposals.json']))
    require(validate(doc,q)==20,'decisions')
    raw=pinned(dest/'labels.zip',pins['labels.zip'])
    require(package(doc,q)==raw,'recovery')
    records=[]
    labels={}
    held=defaultdict(list)
    tokenmap={}
    with ZipFile(BytesIO(raw)) as z:
        for r in q['records']:
            k=r['key']
            name='bugs/labels/'+k+'.txt'
            edit=doc['edits'].get(k)
            if r['kind']=='hold':
                if not edit or edit['action']=='hold':
                    held[r['group']].append(k)
                    continue
                require(not r['prior'] and edit['action']=='revise',k)
                boxes=edit['boxes']
                label=z.read(name)
            else:
                require(not edit and not r['prior'],k)
                boxes=r['gt']
                with ZipFile(reports/r['batch']/'labels.zip') as old:
                    label=old.read(name)
                require(sha(label)==r['label'],k)
            for (c,b),(cls,*xy) in zip(boxes,decode(label,'bugs',(640,480)),strict=True):
                require(c==cls and all(abs(x-y)<1e-5 for x,y in zip(b,xy,strict=True)),k)
            tokenmap[k]=tags(r)
            records.append(dict(key=k,group=r['group'],batch=r['batch'],original=r['sha256'],
                frame=r['frame'],label=sha(label),member=name,classes=[c for c,_ in boxes],
                stage='proposal' if edit else 'initial'))
            labels[name]=label
    dev,_=development()
    _,_,tokens,_=inventory()
    blind={k:fingerprints(identities(v)) for k,v in tokens.items()}
    require(not matches(tokenmap,{k:v[2] for k,v in dev.items()}) and not matches(tokenmap,blind),'source collision')
    groups=defaultdict(list)
    for r in records:
        groups[r['group']].append(r['key'])
    require(len(groups)==30 and len(records)==len(labels)==34,'coverage')
    overlap={g:held[g] for g in groups if g in held}
    require(set(overlap)=={'inat-observer-1361567'},'check additional group links')
    manifest=dict(records=records,groups=groups,held_same_group=overlap,queue=source,recovery=pins,
        names=['Cockroach','Spider'],split=None,training_approved=False,independent_review_verified=False)
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for name,b in labels.items():
            z.writestr(ZipInfo(name),b)
        z.writestr(ZipInfo('manifest.json'),canonical(manifest))
    return manifest,stream.getvalue()

def extend(coverage,inputs,frames,fingerprint):
    m,blob=collect()
    inputs['bugs34']=sha(blob)
    counts=Counter()
    positives=Counter()
    empty=multi=0
    for r in m['records']:
        k=r['key']
        raw=pinned(root/r['batch']/'frames'/(k+'.jpg'),r['frame'])
        frames.append(fingerprint(raw,'bugs/'+k,r['group'],'bugs34'))
        counts.update(r['classes'])
        positives.update(set(r['classes']))
        empty+=not r['classes']
        multi+=len(r['classes'])>1
    require(counts==dict(Cockroach=20,Spider=20) and empty==2 and multi==6,'label counts')
    require(len({f['key'] for f in frames})==len(frames)==828 and
            len({f['sha'] for f in frames})==824,'duplicate membership')
    coverage['profiles']['bugs']['bugs34']=dict(images=34,classes=counts,empty=empty,positive_images=positives)
    coverage['unique']['bugs34']=34
    return dict(groups=len(m['groups']),held_same_group=m['held_same_group'],multi=multi,
                matches_dev794=0,matches_blind110=0,split=None,independent_review_verified=False)

if __name__=='__main__':
    manifest,blob=collect()
    out.mkdir(exist_ok=True)
    save(out/'bugs34.zip',blob)
    print(sha(blob),manifest['held_same_group'])
