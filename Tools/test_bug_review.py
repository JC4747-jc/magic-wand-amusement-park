"""Synthetic decisions in memory only. No review receipts or training input are created."""
from bug_review import audit,canonical,sha,package,validate,json
from io import BytesIO
from zipfile import ZipFile
from copy import deepcopy

def test():
    if not __debug__:raise RuntimeError("enable assertions")
    data=audit()
    edits={r['key']:dict(action='keep' if 'gt' in r else 'hold',boxes=r.get('gt',[]),
                         note='Synthetic check only') for r in data['records']}
    doc=dict(source=sha(canonical(data)),edits=edits)
    with ZipFile(BytesIO(package(doc,data))) as z:
        assert len(z.namelist())==28
        assert sum(not z.read(k) for k in z.namelist())==2
        for r in json.loads(z.read('manifest.json'))['records']:
            key='bugs/labels/'+r['key']+'.txt'
            if r['decision']['action']=='hold':
                assert key not in z.namelist()
            else:
                assert sha(z.read(key))==r['label']==r['source_label']
    pair='inat-photo-281400452'
    edits[pair].update(action='revise',boxes=[['Spider',[200,20,300,200]]])
    with ZipFile(BytesIO(package(doc,data))) as z:
        assert z.read('bugs/labels/'+pair+'.txt')==b'1 0.390625000 0.229166667 0.156250000 0.375000000\n'
    for key,change in [(pair,dict(action='keep')),(pair,dict(note='')),(pair,dict(boxes=[])),
                       (pair,dict(boxes=[['Spider',[0,0,200,200]]])),(pair,dict(action='negative')),
                       ('inat-photo-745868101',dict(action='negative'))]:
        bad=deepcopy(doc)
        bad['edits'][key].update(change)
        try:validate(bad,data)
        except ValueError:continue
        raise AssertionError(change)
    print('27 original label hashes, 2 empty labels, 23 holds, 1 edit and 6 rejection cases OK')

if __name__=='__main__':test()
