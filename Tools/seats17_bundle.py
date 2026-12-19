"""Freeze only provisional labels and source IDs. No image bytes or split assignment."""
from zipfile import ZipFile, ZipInfo
from io import BytesIO
from sofa_field import json,Path,pinned,require,verify,CLASSES,save,canonical,sha,root
batches={'office-20261219':'21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945',
         'lounge-20261219':'a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1'}
def build():
    buf=BytesIO()
    rows=[]
    with ZipFile(buf,'w') as z:
        for d,h in batches.items():
            base=Path('Reports')/d
            doc=json.loads(pinned(base/'binding.json',h))
            require(doc['split'] is None and not doc['training_approved'] and doc['classes']['room']==CLASSES['room'],d)
            for r in doc['records']:
                if 'hold' in r:continue
                key=str(r['source']['id'])
                m='labels/room/commons-'+key+'.txt'
                data=pinned(base/m,r['label'])
                row=dict(profile='room',key=key,member=m,local=f'{d}/{key}.jpg',image=r['sha256'],gt=r['gt'],size=r['size'],label=r['label'])
                pinned(root/row['local'],row['image'])
                verify(data,row)
                rows.append(row)
                z.writestr(ZipInfo(m),data)
        require(len(rows)==len({r['image'] for r in rows})==len({r['key'] for r in rows})==17 and sum(len(r['gt']) for r in rows)==39,'coverage')
        z.writestr(ZipInfo('index.json'),canonical(dict(records=rows,classes={'room':CLASSES['room']},sources=batches,independent_test=False,training_approved=False)))
    save(Path('Reports/lounge-20261219/seats17.zip'),buf.getvalue())
    print(sha(buf.getvalue()))
if __name__=='__main__':build()
