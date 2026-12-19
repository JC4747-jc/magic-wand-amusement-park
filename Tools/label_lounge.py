"""Check individual seats on the lounge supplement. No split or training."""
from lounge_collect import collect,ids,dest
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
    25266301:[[108,193,481,302]],
    39268571:[[114,161,457,351]],
    78836084:[[20,239,129,334],[67,223,154,297],[102,212,169,276],[117,208,174,261],[131,202,183,244],
              [193,198,245,233],[244,197,295,228],[293,197,348,244],
              [350,202,411,252],[361,211,438,267],[378,221,454,284],[381,226,472,308]],
    83777134:[[123,173,329,293]],
    70238355:[[0,65,482,254]],
    121494099:[[0,24,414,375],[318,0,500,178]],
    34596349:[[136,77,379,187]],
    26693790:[[0,176,374,380]],
}
holds={
    6819962:'near leather seat cut off, single vs multi unresolved',
    8770146:'dining displays behind sectional, unresolved seat count',
    81661971:'inverted chairs at top edge, unclear number',
    25500681:'modular lounge seats, unclear group boundaries',
    37373874:'cropped and interleaved lobby chairs',
    25121495:'backless sections, bench vs sofa unresolved',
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
    zoom='299e08cce83c6245fccf8943defe5e2ca14d874ebbd2242e4d54eb2a4a729621'
    pinned(dest/'read-78836084.jpg',zoom)
    pairs=Counter()
    sheet=Image.new('RGB',(1000,3000))
    offset=[0,0]
    for r in rows:
        s=r['source']
        i=s['id']
        require(not tags(s)&seen and r['sha256'] not in blind,i)
        seen.update(tags(s))
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'lounge')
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
            c=int(i!=78836084)
            lines.append(str(c)+' '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append([CLASSES['room'][c],b])
            draw.rectangle((x,y,X-1,Y-1),outline=['cyan','yellow','lime','magenta','red'][j%5],width=1)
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
    doc=dict(records=rows,inputs=inputs,tree=tree,bronze=bronze,sofa=sofa,office=office,zoom=zoom,pairs=pairs,blindHashes=len(blind),classes={'room':CLASSES['room']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()




