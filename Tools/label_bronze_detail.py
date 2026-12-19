"""Check supplemental bronze animal boxes. Hold ambiguous material and complex figures."""
from bronze_detail import collect,ids,dest
from label_tree_detail import (quarantine,development,root,Path,pinned,json,require,save,
    canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO,Counter,tags,fingerprint,match)
out=Path('Reports')/dest.name
boxes={
    158488281:[[19,37,483,401]],
    122568308:[[38,23,483,390]],
    13577587:[[29,113,255,274],[289,209,334,266]],
}
holds={
    166227584:'pagoda incense burners, animal versus whole vessel policy unresolved',
    2388593:'boar and dogs overlap, material not stated for each subject',
    148160609:'seated human sculpture in frame with dog; material and scope unclear',
    46140081:'mixed materials and small dog merges with human cloak',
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
    pairs=Counter()
    sheet=Image.new('RGB',(500,1400))
    y0=0
    for r in rows:
        s=r['source']
        i=s['id']
        require(not tags(s)&seen and r['sha256'] not in blind,i)
        seen.update(tags(s))
        raw=pinned(dest/f'{i}.jpg',r['sha256'])
        fp=fingerprint(raw,str(i),str(i),'bronze_detail')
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
        for b in boxes[i]:
            x,y,X,Y=b
            require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['statue']==['Statue','BronzeBeast'],i)
            lines.append('1 '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
            gt.append(['BronzeBeast',b])
            draw.rectangle((x,y,X-1,Y-1),outline='cyan',width=1)
        label=('\n'.join(lines)+'\n').encode()
        verify(label,dict(profile='statue',gt=gt,size=r['size']))
        r.update(gt=gt,label=sha(label),status='pending-review')
        save(out/'labels/statue'/f'commons-{i}.txt',label)
        sheet.paste(im,(0,y0))
        y0+=h
    require(0<y0<=sheet.height,'review height')
    buf=BytesIO()
    sheet.crop((0,0,500,y0)).save(buf,format='JPEG',quality=96)
    save(dest/'review.jpg',buf.getvalue())
    doc=dict(records=rows,inputs=inputs,tree=tree,pairs=pairs,blindHashes=len(blind),classes={'statue':CLASSES['statue']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()
