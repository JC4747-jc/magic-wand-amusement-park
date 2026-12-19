"""Draft bedroom context labels after checking 927 development rows."""
from indoor_mix import acquire,folder,ids,pinned,require,json,Path,prior,root
from label_tree_meadow import (fingerprint,match,save,canonical,sha,verify,CLASSES,
    Image,ImageDraw,BytesIO,ZipFile,ZipInfo,Counter,reports)
from six786 import screen,target
from legacy45 import extend
from field_coverage import decode
out=reports/folder.name
boxes={
 53252821:[(2,[76,74,396,281])],
 30847754:[(2,[124,158,363,302])],
 109734763:[(2,[50,151,166,375]),(0,[222,193,283,313])],
 15696659:[(2,[6,134,490,359])],
 37788135:[(2,[24,169,302,332]),(0,[364,212,435,271]),(0,[305,258,448,332])],
 64265394:[(2,[0,61,500,375])],
 74088171:[(2,[49,145,312,322]),(0,[316,170,361,244]),(0,[412,191,468,263])],
 110357068:[(2,[41,172,292,328])],
}
holds={
 129095608:'Canopy bed cropped with multiple mirror reflections and furniture occlusion.',
 89573326:'Rear seat behind canopy post may be an armchair or a sofa.',
 197057319:'Cropped loft bed, lower seat width ambiguous.',
 37110448:'Rear dining chairs overlap with high stools, count uncertain.',
}

def build():
    rows=acquire()
    require([r['source']['id'] for r in rows]==ids and set(ids)==set(boxes)|set(holds)
            and not set(boxes)&set(holds),'scope')
    names=CLASSES['room']
    require(names==['chair','couch','bed','dining table'],'class order')
    frames,inputs=[],{}
    screen(target.parent,inputs,{},frames,fingerprint)
    extend(inputs,frames,fingerprint)
    animal='bronze-animals-20261219'
    inputs[animal+'/binding.json']=prior['bronze-animals']
    for t in json.loads(pinned(reports/animal/'binding.json',prior['bronze-animals']))['records']:
        raw=pinned(root/animal/(str(t['source']['id'])+'.jpg'),t['sha256'])
        frames.append(fingerprint(raw,t['key'],t['group'],'animals'))
    require(len(frames)==927,'inventory')
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as archive:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            key='room/commons-'+str(i)
            r.update(key=key,group=key,split=None)
            fp=fingerprint(raw,key,r['group'],'indoor')
            for t in frames:
                require(not match(fp,t),(key,t['key']))
                pairs[t['split']]+=1
            frames.append(fp)
            if i not in boxes:
                r.update(status='hold',reason=holds[i])
                continue
            rects=boxes[i]
            im=Image.open(BytesIO(raw)).convert('RGB')
            w,h=im.size
            draw=ImageDraw.Draw(im)
            lines=[]
            for cls,(x,y,X,Y) in rects:
                require(0<=x<X<=w and 0<=y<Y<=h,i)
                coords=((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
                lines.append(str(cls)+' '+' '.join(format(v,'.17g') for v in coords))
                draw.rectangle((x,y,X-1,Y-1),outline='cyan' if cls else 'magenta',width=2)
            label=('\n'.join(lines)+'\n').encode()
            gt=[[names[cls],b] for cls,b in rects]
            verify(label,dict(profile='room',gt=gt,size=r['size']))
            member=key.replace('room/','room/labels/')+'.txt'
            archive.writestr(ZipInfo(member),label)
            buf=BytesIO()
            im.save(buf,format='PNG')
            save(folder/f'check-{i}.png',buf.getvalue())
            r.update(gt=gt,member=member,label=sha(label),overlay=sha(buf.getvalue()),status='pending-review')
    require(sum(pairs.values())==927*12+66,'comparisons')
    with ZipFile(BytesIO(stream.getvalue())) as z:
        require(len(z.namelist())==len(boxes) and z.testzip() is None,'archive')
        for r in rows:
            if r['status']=='hold':continue
            b=z.read(r['member'])
            require(sha(b)==r['label'],r['key'])
            for (c,*xy),(k,rect) in zip(decode(b,'room',r['size']),r['gt'],strict=True):
                require(c==k and max(abs(x-y) for x,y in zip(xy,rect,strict=True))<1e-5,r['key'])
    doc=dict(records=rows,inputs=inputs,prior=prior,pairs=pairs,classes=names,
             labels=sha(stream.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    out.mkdir(exist_ok=True)
    save(out/'labels.zip',stream.getvalue())
    save(out/'binding.json',canonical(doc))
    print(sum(r['bytes'] for r in rows),pairs,sha(canonical(doc)),doc['labels'])
if __name__=='__main__':build()
