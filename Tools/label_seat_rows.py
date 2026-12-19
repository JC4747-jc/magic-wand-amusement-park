"""Draft dense chair labels after checking 939 development rows."""
from seat_rows import acquire,folder,ids,pinned,require,json,Path,prior,root
from label_tree_meadow import (fingerprint,match,save,canonical,sha,verify,CLASSES,
    Image,ImageDraw,BytesIO,ZipFile,ZipInfo,Counter,reports)
from six786 import screen,target
from legacy45 import extend
from field_coverage import decode
out=reports/folder.name
boxes={
 'f3de8eb609cd1018':[(0,b) for b in [[90,269,805,1024],[250,137,710,641],[464,68,818,450],[661,29,970,409]]],
 'f0ec9c4728c00172':[(0,b) for b in [[124,756,336,1024],[429,779,614,839],[749,776,966,1024],
    [35,835,292,1024],[345,882,675,1024],[954,888,1024,1024]]],
 '56e803d5e8c580e0':[(0,b) for b in [
    [27,421,94,523],[169,399,205,418],[209,397,236,416],[79,438,146,514],[149,426,214,493],
    [219,410,277,479],[0,564,82,681],[117,469,188,611],[160,509,283,660],[236,480,328,619],
    [490,451,527,490],[578,444,623,468],[689,450,728,476],[726,480,813,614],[651,514,759,652],
    [588,382,634,451],[903,555,958,681],[1001,542,1024,567],[980,656,1024,681]]],
}
holds={
 '5c24a157dc99ac6b':'Showroom background has many overlapping sofa and chair fragments.',
 'a86c99772420c77e':'Lower right cropped upholstered seat could be one armchair or couch.',
 '582cb18866f78e79':'Office desk legs and casters obscure the number of rear seats.',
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
    batch='indoor-mix-20261219'
    inputs[batch+'/binding.json']=prior['indoor-mix']
    for t in json.loads(pinned(reports/batch/'binding.json',prior['indoor-mix']))['records']:
        raw=pinned(root/batch/(str(t['source']['id'])+'.jpg'),t['sha256'])
        frames.append(fingerprint(raw,t['key'],t['group'],'bedrooms'))
    require(len(frames)==939,'inventory')
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as archive:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            key='room/oi-'+str(i)
            r.update(key=key,group=key,split=None)
            fp=fingerprint(raw,key,r['group'],'seats')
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
            save(folder/f'review-{i}.png',buf.getvalue())
            r.update(gt=gt,member=member,label=sha(label),overlay=sha(buf.getvalue()),status='pending-review')
    require(sum(pairs.values())==939*6+15,'comparisons')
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
    save(out/'review-labels.zip',stream.getvalue())
    save(out/'review-binding.json',canonical(doc))
    print(sum(r['bytes'] for r in rows),pairs,sha(canonical(doc)),doc['labels'])
if __name__=='__main__':build()
