"""Check supplemental sofa and chair boxes. Hold ambiguous material and complex figures."""
from sofa_detail import collect,ids,dest
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
    36647819:[[12,84,430,344]],
    53325357:[[1,177,441,331]],
    68925543:[[26,74,429,391],[470,59,500,137]],
    79485214:[[129,399,386,510]],
    97856261:[[0,101,483,375]],
    131581484:[[95,76,378,190],[113,190,260,312],[259,188,407,313]],
    168615958:[[130,65,424,375]],
    198848151:[[36,89,478,313],[29,70,97,159]],
}
holds={
    14843302:'many overlapping display seats, ambiguous rear row',
    26404592:'dark cropped lower right furniture overlaps black couch',
    30025972:'two bench-like units, rear stools and unclear class',
    132383545:'other partial seats at top and right unresolved',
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
    pairs=Counter()
    sheet=Image.new('RGB',(1000,2100))
    offset=[0,0]
    for r in rows:
        s=r['source']
        i=s['id']
        require(not tags(s)&seen and r['sha256'] not in blind,i)
        seen.update(tags(s))
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'sofa_detail')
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
            lines.append(('0 ' if j else '1 ')+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append(['chair' if j else 'couch',b])
            draw.rectangle((x,y,X-1,Y-1),outline='yellow' if j else 'cyan',width=1)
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
    doc=dict(records=rows,inputs=inputs,tree=tree,bronze=bronze,pairs=pairs,blindHashes=len(blind),classes={'room':CLASSES['room']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()
