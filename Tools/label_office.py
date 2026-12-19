"""Check visible chair extents on the office supplement. No split or training."""
from office_collect import collect,ids,dest
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
    104844844:[[170,140,325,370]],
    204321811:[[134,179,223,305]],
    160011846:[[0,178,121,366],[115,177,218,334],[220,178,323,326],[325,163,427,304],[423,161,500,287]],
    131078835:[[109,104,396,604]],
    18635120:[[17,114,160,322],[138,115,252,281],[276,123,397,290],[339,129,483,332],[173,137,327,371]],
    97810425:[[235,275,282,346],[349,281,399,348]],
    114444894:[[233,178,309,311],[287,181,370,325]],
    3464162:[[78,104,432,578]],
    153507119:[[70,112,411,576]],
}
holds={
    70751657:'loft bed extends outside view, desk and bed frame boundary unresolved',
    130370387:'count of chairs behind desks uncertain',
    50742891:'extra chair fragments at margins and across desk uncertain',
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
    pairs=Counter()
    sheet=Image.new('RGB',(1000,3000))
    offset=[0,0]
    for r in rows:
        s=r['source']
        i=s['id']
        require(not tags(s)&seen and r['sha256'] not in blind,i)
        seen.update(tags(s))
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'office')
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
        for j,b in enumerate(boxes[i]):
            x,y,X,Y=b
            require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['room'][:2]==['chair','couch'],i)
            lines.append('0 '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append(['chair',b])
            draw.rectangle((x,y,X-1,Y-1),outline=['cyan','yellow','lime','magenta','red'][j],width=1)
        label=('\n'.join(lines)+'\n').encode()
        verify(label,dict(profile='room',gt=gt,size=r['size']))
        r.update(gt=gt,label=sha(label),status='pending-review')
        save(out/'labels/room'/f'commons-{i}.txt',label)
        col=offset.index(min(offset))
        sheet.paste(im,(col*500,offset[col]))
        offset[col]+=h
    y0=max(offset)
    require(0<y0<=sheet.height,'review height')
    buf=BytesIO()
    sheet.crop((0,0,1000,y0)).save(buf,format='JPEG',quality=96)
    save(dest/'review.jpg',buf.getvalue())
    doc=dict(records=rows,inputs=inputs,tree=tree,bronze=bronze,sofa=sofa,pairs=pairs,blindHashes=len(blind),classes={'room':CLASSES['room']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()


