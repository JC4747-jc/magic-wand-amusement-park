"""Draft animal sculpture labels after checking the 915-row development inventory."""
from bronze_animals import acquire,folder,ids,pinned,require,json,Path,garden
from label_tree_meadow import (fingerprint,match,save,canonical,sha,verify,CLASSES,
    Image,ImageDraw,BytesIO,ZipFile,ZipInfo,Counter,reports)
from six786 import screen,target
from legacy45 import extend
from field_coverage import decode
out=reports/folder.name
boxes={
 33523352:[[187,132,331,386]],
 5213930:[[132,45,410,258]],
 26516959:[[208,95,344,269]],
 32713272:[[49,32,451,399]],
 37813549:[[3,4,495,291]],
 61469529:[[186,127,382,345]],
 11230901:[[15,8,487,379]],
 49622869:[[137,66,406,307]],
}
holds={
 149027775:'Interlocked animal figures. Rear legs and torso boundaries unclear.',
 16288035:'Distant cluster of animals and rocks, count uncertain.',
 45068313:'Several overlapping partial horse heads, uncertain extent of shared supports.',
 35142238:'Wheeled vessel with decorative frieze. Bronze Age does not establish animal sculpture class.',
}

def build():
    rows=acquire()
    require([r['source']['id'] for r in rows]==ids and set(ids)==set(boxes)|set(holds)
            and not set(boxes)&set(holds),'scope')
    names=CLASSES['statue']
    require(names==['Statue','BronzeBeast'],'class order')
    frames,inputs=[],{}
    screen(target.parent,inputs,{},frames,fingerprint)
    extend(inputs,frames,fingerprint)
    require(len(frames)==915 and inputs['statue-garden-20261219/binding.json']==garden,'inventory')
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as archive:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            key='statue/commons-'+str(i)
            r.update(key=key,group=key,split=None)
            fp=fingerprint(raw,key,r['group'],'animals')
            for t in frames:
                require(not match(fp,t),(key,t['key']))
                pairs[t['split']]+=1
            frames.append(fp)
            if i not in boxes:
                r.update(status='hold',reason=holds[i])
                continue
            cls,rects=1,boxes[i]
            im=Image.open(BytesIO(raw)).convert('RGB')
            w,h=im.size
            draw=ImageDraw.Draw(im)
            lines=[]
            for x,y,X,Y in rects:
                require(0<=x<X<=w and 0<=y<Y<=h,i)
                coords=((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
                lines.append(str(cls)+' '+' '.join(format(v,'.17g') for v in coords))
                draw.rectangle((x,y,X-1,Y-1),outline='cyan' if cls else 'magenta',width=2)
            label=('\n'.join(lines)+'\n').encode()
            gt=[[names[cls],b] for b in rects]
            verify(label,dict(profile='statue',gt=gt,size=r['size']))
            member=key.replace('statue/','statue/labels/')+'.txt'
            archive.writestr(ZipInfo(member),label)
            buf=BytesIO()
            im.save(buf,format='PNG')
            save(folder/f'check-{i}.png',buf.getvalue())
            r.update(gt=gt,member=member,label=sha(label),overlay=sha(buf.getvalue()),status='pending-review')
    require(sum(pairs.values())==915*12+66,'comparisons')
    with ZipFile(BytesIO(stream.getvalue())) as z:
        require(len(z.namelist())==len(boxes) and z.testzip() is None,'archive')
        for r in rows:
            if r['status']=='hold':continue
            b=z.read(r['member'])
            require(sha(b)==r['label'],r['key'])
            for (c,*xy),(k,rect) in zip(decode(b,'statue',r['size']),r['gt'],strict=True):
                require(c==k and max(abs(x-y) for x,y in zip(xy,rect,strict=True))<1e-5,r['key'])
    doc=dict(records=rows,inputs=inputs,pairs=pairs,classes=names,
             labels=sha(stream.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    out.mkdir(exist_ok=True)
    save(out/'labels.zip',stream.getvalue())
    save(out/'binding.json',canonical(doc))
    print(sum(r['bytes'] for r in rows),pairs,sha(canonical(doc)),doc['labels'])
if __name__=='__main__':build()
