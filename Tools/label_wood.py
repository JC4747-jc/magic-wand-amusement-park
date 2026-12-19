"""Audit room labels independently of source boxes, including one coffee-table control."""
from wood_collect import collect,ids,dest,identities,pins,commons
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
    18542990:[(1,[34,52,462,331])],
    '7c3b876233adde13':[(2,[0,88,1024,683])],
    'f6b18f69ec5b4f5c':[(2,[676,550,1024,768])],
    'e916dd0b766b2f40':[(1,[0,297,648,634])],
    'd7d3cd41bacca7b5':[],
    '4b73b48c7858ae18':[(0,[0,75,268,370]),(1,[343,56,856,345]),(1,[206,207,1024,768]),(1,[734,38,1024,252])],
    'ef87eba394783972':[(2,[0,242,837,683]),(0,[890,422,1024,653])],
    '1fd97b32298d03ae':[(0,[186,161,732,768])],
}
holds={
    19572440:'daybed or upholstered storage bench',
    38848034:'wood bench or convertible sleeping furniture',
    'c4f2aabceda78470':'massage table, not a clear sleeping bed',
    'c8dd79406a936789':'hanging cradle, taxonomy unclear',
    'eb6a86761c81fcad':'picnic set, dining vs coffee table unresolved',
    'a60adec7b6f984e2':'workbench or low table, no scale reference',
    '9c1cc45179a1aaba':'distant left seat width, matching ottoman and right crop unresolved',
}
def build():
    seen,blind=quarantine()
    rows=collect()
    require([r['source']['id'] for r in rows]==ids and set(ids)==boxes.keys()|holds.keys() and not boxes.keys()&holds.keys(),'coverage')
    inputs={}
    known=list(development(inputs))
    require(Counter(t['split'] for t in known)=={'train':635,'valid':96},'split')
    tree='fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'
    for r in json.loads(pinned(Path('Reports/tree-detail-20261219/r2/binding.json'),tree))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'tree-detail-20261219'/(k+'.jpg'),r['sha256']),k,k,'tree_detail'))
    bronze='8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a'
    for r in json.loads(pinned(Path('Reports/bronze-detail-20261219/binding.json'),bronze))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'bronze-detail-20261219'/(k+'.jpg'),r['sha256']),k,k,'bronze_detail'))
    sofa='0111c87817cae4ae165dd39e9ada6adaf22e64eb018888ada57dccf402d0fb5f'
    for r in json.loads(pinned(Path('Reports/sofa-detail-20261219/binding.json'),sofa))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'sofa-detail-20261219'/(k+'.jpg'),r['sha256']),k,k,'sofa_detail'))
    office='21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945'
    for r in json.loads(pinned(Path('Reports/office-20261219/binding.json'),office))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'office-20261219'/(k+'.jpg'),r['sha256']),k,k,'office'))
    lounge='a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1'
    for r in json.loads(pinned(Path('Reports/lounge-20261219/binding.json'),lounge))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'lounge-20261219'/(k+'.jpg'),r['sha256']),k,k,'lounge'))
    pairs=Counter()
    sheet=Image.new('RGB',(1000,3000))
    offset=[0,0]
    for r in rows:
        s=r['source']
        i=s['id']
        keys=tags(s) if i in commons else identities(s)
        require(not keys&seen and r['sha256'] not in blind,i)
        seen.update(keys)
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'wood')
        for t in known:
            require(not match(fp,t),(i,t['key']))
            pairs[t['split']]+=1
        known.append(fp)
        if i in holds:
            r['hold']=holds[i]
            continue
        im=Image.open(BytesIO(raw)).convert('RGB')
        w,h=im.size
        draw=ImageDraw.Draw(im)
        lines=[]
        gt=[]
        for j,(c,b) in enumerate(boxes[i]):
            x,y,X,Y=b
            require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['room'][:3]==['chair','couch','bed'],i)
            lines.append(str(c)+' '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append([CLASSES['room'][c],b])
            draw.rectangle((x,y,X-1,Y-1),outline=['cyan','yellow','lime','magenta','red'][j%5],width=3)
        label=('\n'.join(lines)+'\n').encode() if lines else b''
        verify(label,dict(profile='room',gt=gt,size=r['size']))
        r.update(gt=gt,label=sha(label),status='pending-review')
        r['member']='labels/room/'+('commons-' if i in commons else 'oi-')+str(i)+'.txt'
        save(out/r['member'],label)
        im.thumbnail((500,500))
        h=im.height
        col=offset.index(min(offset))
        sheet.paste(im,(col*500,offset[col]))
        offset[col]+=h
    y0=max(offset)
    require(0<y0<=sheet.height,'review height')
    buf=BytesIO()
    sheet.crop((0,0,1000,y0)).save(buf,format='JPEG',quality=96)
    save(dest/'review.jpg',buf.getvalue())
    doc=dict(records=rows,inputs=inputs,tree=tree,bronze=bronze,sofa=sofa,office=office,lounge=lounge,metadata=pins,pairs=pairs,blindHashes=len(blind),classes={'room':CLASSES['room']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()






