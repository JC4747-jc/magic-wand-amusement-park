"""Recover archived probe provenance and draft visible boxes, without changing any split."""
from zipfile import ZipFile
from label_tree_detail import (root,pinned,require,quarantine,Path,json,Image,ImageDraw,
                               BytesIO,verify,CLASSES,save,canonical,sha,Counter)
out=Path('Reports/legacy45-20261219')
archive='edge-chair-20261219/supplement63.zip'
pin='f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152'
drafts={
    70751657:[['bed',[64,0,460,375]],['chair',[255,211,388,375]]],
    78674527:[['Tree',[0,18,500,352]]],
    59949377:[['Tree',[65,13,402,346]]],
}

def read(inputs):
    _,blind=quarantine()
    inputs[archive]=pin
    with ZipFile(BytesIO(pinned(Path('Reports')/archive,pin))) as z:
        index=json.loads(z.read('index.json'))
    rows={}
    for group,(batch,h) in index['inputs'].items():
        name=batch+'/binding.json'
        inputs[name]=h
        binding=json.loads(pinned(Path('Reports')/name,h))
        for r in binding['records']:
            if 'hold' not in r:
                continue
            s=r['source']
            i=str(s['id'])
            key=('oi-' if 'account' in s else 'commons-')+i
            require('gt' not in r and key not in rows and r['sha256'] not in blind,key)
            path=Path(batch.split('/')[0])/(i+'.jpg')
            rows[key]=dict(**r,key=key,batch=group,local=path.as_posix())
    require(len(rows)==len(index['held'])==45 and set(rows)==set(index['held']),'archive')
    return rows

def extend(inputs,frames,fingerprint):
    rows=read(inputs)
    for key,r in rows.items():
        data=pinned(root/r['local'],r['sha256'])
        frames.append(fingerprint(data,'legacy/'+key,key,'legacy'))
    require(len(frames)==len({f['key'] for f in frames})==915,'legacy coverage')
    return dict(Counter(r['batch'] for r in rows.values()))

def build():
    inputs={}
    rows=read(inputs)
    count=0
    for key,r in rows.items():
        raw=pinned(root/r['local'],r['sha256'])
        s=r['source']
        i=s['id']
        if i not in drafts:
            continue
        p=s['profile']
        with Image.open(BytesIO(raw)) as image:
            require(image.size==tuple(r['size']) and image.getexif().get(274,1)==1,key)
            im=image.convert('RGB')
        w,h=im.size
        lines=[]
        for j,(cls,box) in enumerate(drafts[i]):
            x,y,X,Y=box
            require(0<=x<X<=w and 0<=y<Y<=h,key)
            values=((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
            lines.append(str(CLASSES[p].index(cls))+' '+' '.join(format(v,'.17g') for v in values))
            ImageDraw.Draw(im).rectangle((x,y,X-1,Y-1),outline=['cyan','yellow'][j],width=2)
        label=('\n'.join(lines)+'\n').encode()
        verify(label,dict(profile=p,gt=drafts[i],size=r['size']))
        r['proposal']=dict(gt=drafts[i],label=sha(label),status='pending-review')
        save(out/'drafts'/p/(key+'.txt'),label)
        preview=root/'legacy45-20261219'
        preview.mkdir(exist_ok=True)
        im.save(preview/(key+'.png'))
        count+=1
    require(count==len(drafts),'draft coverage')
    save(out/'index.json',canonical(dict(inputs=inputs,rows=rows,split=None,training_approved=False)))

if __name__=='__main__':
    build()
