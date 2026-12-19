"""Isolated tree supplemental pool. Never load blind images or model outputs."""
from tree_detail import collect,dest,ids
from sofa_field import root,Path,pinned,json,require,save,canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO
from label_sofa_field import tags,scan,history,batches,Counter
from audit_picf_groups import development_725,fingerprint,match
from chair_review import dining,extra,base
out=Path('Reports')/dest.name/'r2'

boxes={
    183153948:[164,104,405,261],
    178297200:[151,16,302,230],
    93659342:[51,29,479,367],
    80043303:[239,104,281,144],
    8822830:[90,42,397,306],
    52334821:[31,12,466,554],
    48391767:[51,26,430,290],
}
holds={
    55446788:'top, left branches and base cropped',
    15333899:'conifer base and separate background trees cannot be reliably separated',
    78674527:'canopy touches frame on both sides and merges with right foreground',
    81444844:'base cropped, adjacent canopy on right',
    59949377:'other conifers and partially overlapping left branches',
}

def quarantine():
    _,seen,blind=scan()
    history(seen)
    for batch,(pin,_) in batches.items():
        for r in json.loads(pinned(Path('Reports')/batch/'binding.json',pin))['records']:
            seen.update(tags(r['source']))
    for folder,pin in [('six-blind-queue-20261218','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'),
                       ('field-groups-20261219','ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda'),
                       ('sofa-field-20261219','263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad')]:
        blind.update(t['hash'] for t in json.loads(pinned(Path('Reports')/folder/'queue.json',pin))['mapping'])
    require(len(blind)==110,'quarantine')
    return seen,blind

def development(inputs):
    yield from development_725(base,inputs,{})
    for name,path,h in [('dining-fit',dining,'ea75e3b3970cf4354389db50e98a49d9e3795949a5fd33d11e4d876158f931b6'),
                        ('chair-review',extra,'b1ead4999fb4a842bf801a31f3f8f2b1d9e2b3810441268d9a0f4d2538404673')]:
        doc=json.loads(pinned(Path('Reports')/(name+'-20261219')/'manifest.json',h))
        inputs[name]=h
        for f,expected in doc['files'].items():
            if f.startswith('images/'):
                key=Path(f).stem
                yield fingerprint(pinned(path/f,expected),key,key,'train')

def build():
    seen,blind=quarantine()
    rows=collect()
    require([r['source']['id'] for r in rows]==ids and set(ids)==boxes.keys()|holds.keys() and not boxes.keys()&holds.keys(),'coverage')
    inputs={}
    known=list(development(inputs))
    require(Counter(t['split'] for t in known)=={'train':635,'valid':96},'split')
    require(len({t['sha'] for t in known})==727,'unique')
    pairs=Counter()
    sheet=Image.new('RGB',(1000,2000),'#222222')
    offset=[0,0]
    for row in rows:
        s=row['source']
        i=s['id']
        require(not tags(s)&seen and row['sha256'] not in blind,i)
        seen.update(tags(s))
        raw=pinned(dest/f'{i}.jpg',row['sha256'])
        fp=fingerprint(raw,str(i),str(i),'supplement')
        for t in known:
            require(not match(fp,t),(i,t['key']))
            pairs[t['split']]+=1
        known.append(fp)
        if i in holds:
            row['hold']=holds[i]
            continue
        im=Image.open(BytesIO(raw)).convert('RGB')
        w,h=im.size
        x,y,X,Y=boxes[i]
        require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['tree']==['Tree'],i)
        label=('0 '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h))+'\n').encode()
        gt=[['Tree',boxes[i]]]
        verify(label,dict(profile='tree',gt=gt,size=row['size']))
        row.update(gt=gt,label=sha(label),status='pending-review')
        save(out/'labels/tree'/f'commons-{i}.txt',label)
        draw=ImageDraw.Draw(im)
        draw.rectangle((x,y,X-1,Y-1),outline='magenta',width=1)
        col=offset.index(min(offset))
        sheet.paste(im,(col*500,offset[col]))
        offset[col]+=h
    require(max(offset)<=sheet.height,'review height')
    buf=BytesIO()
    sheet.crop((0,0,1000,max(offset))).save(buf,format='JPEG',quality=96)
    save(dest/'review-r2.jpg',buf.getvalue())
    doc=dict(records=rows,inputs=inputs,pairs=pairs,blindHashes=len(blind),classes={'tree':CLASSES['tree']},
             review=sha(buf.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()
