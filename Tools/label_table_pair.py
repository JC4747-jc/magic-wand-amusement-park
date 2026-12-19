"""Visible chair and dining table targets. Coffee table and console controls."""
from table_pair import collect,ids,dest,identities,pins,wood
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
 '4e8a3deb19536f31':[(0,[0,325,158,726]),(0,[807,401,1024,768])],
 'd9ee0aa080c3f5a1':[(0,[0,596,131,686]),(0,[188,437,325,524]),(0,[463,386,642,686])],
 '5a883350d0ae01a3':[(0,[562,528,742,939])],
 '8d0b1e22cc02c96a':[(0,[317,532,768,1024])],
 'ee248bd9c09cba0c':[(0,[0,283,450,667]),(1,[159,163,491,376]),(1,[535,147,919,366])],
 '96cf8b51e360e98e':[],
 '238450f5d97b2d2b':[],
 'd2fd5a5b75deb8e6':[(3,[0,673,768,1024])],
 '78b957aaaef79d41':[(3,[0,187,768,1024]),(0,[30,0,190,262]),(0,[0,91,148,393]),(0,[673,96,768,360])],
}
holds={
 '57a195b110e42fc9':'billiard table, distant partly hidden seats',
 'b71159cebfb83e6e':'mobile cabin table covered in papers, function unclear',
 '106c8de22ed8d1d4':'occluded rear seats and right edge uncertain',
 'fdd6b016045ea8bf':'cabinet detail, cropped chair on right',
 '8570a80de81224f1':'tableware closeup, surface type unresolved',
 '19154348693be6b6':'round table without scale cues',
 'c2d21f63fc61294b':'dark rear bench vs sofa unresolved',
 'eb13c121a0995f2a':'patio table with benches and extra partial seat',
 '0fe036c8ee34fb29':'defocused rear chairs unresolved',
 '0b03c518162a867e':'beer glass obscures rear furniture',
 '11f411d10708dbb0':'drink obscures rear seats and tables',
 '0b050a6f79e6b255':'gift display, dining function unknown',
}
def build(collect=collect,ids=ids,dest=dest,boxes=boxes,holds=holds,pair=None):
    out=Path('Reports')/dest.name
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
    for r in json.loads(pinned(Path('Reports/wood-20261219/binding.json'),wood))['records']:
        k=str(r['source']['id'])
        known.append(fingerprint(pinned(root/'wood-20261219'/(k+'.jpg'),r['sha256']),k,k,'wood'))
    if pair:
        for r in json.loads(pinned(Path('Reports/table-pair-20261219/binding.json'),pair))['records']:
            k=str(r['source']['id'])
            known.append(fingerprint(pinned(root/'table-pair-20261219'/(k+'.jpg'),r['sha256']),k,k,'table_pair'))
    pairs=Counter()
    sheet=Image.new('RGB',(1000,4000 if pair else 3000))
    offset=[0,0]
    for r in rows:
        s=r['source']
        i=s['id']
        keys=identities(s)
        require(not keys&seen and r['sha256'] not in blind,i)
        seen.update(keys)
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'edge_chair' if pair else 'table_pair')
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
            require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['room']==['chair','couch','bed','dining table'],i)
            lines.append(str(c)+' '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append([CLASSES['room'][c],b])
            draw.rectangle((x,y,X-1,Y-1),outline=['cyan','yellow','lime','magenta','red'][j%5],width=3)
        label=('\n'.join(lines)+'\n').encode() if lines else b''
        verify(label,dict(profile='room',gt=gt,size=r['size']))
        r.update(gt=gt,label=sha(label),status='pending-review')
        r['member']='labels/room/'+'oi-'+str(i)+'.txt'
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
    doc=dict(records=rows,inputs=inputs,tree=tree,bronze=bronze,sofa=sofa,office=office,lounge=lounge,wood=wood,metadata=pins,pairs=pairs,blindHashes=len(blind),classes={'room':CLASSES['room']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    if pair:doc['table_pair']=pair
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()








