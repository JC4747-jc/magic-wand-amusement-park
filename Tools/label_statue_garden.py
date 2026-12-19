"""Supplemental sculpture labels, with an explicit same-object restriction."""
from statue_garden import acquire,folder,prior,root,ids,pinned,require,json,Path
from label_tree_meadow import (inventory,base,extend,development_725,fingerprint,match,save,canonical,
    sha,verify,CLASSES,Image,ImageDraw,BytesIO,ZipFile,ZipInfo,Counter,reports)
from field_coverage import decode
out=reports/folder.name
boxes={
 35617038:(1,[[184,115,348,257]]),
 12736916:(1,[[3,51,500,303]]),
 49324995:(1,[[21,36,465,217]]),
 49622905:(1,[[140,102,387,509]]),
 188621027:(1,[[78,38,426,401]]),
 35159801:(1,[[38,27,453,278]]),
 136580934:(1,[[78,72,231,259],[244,24,434,259]]),
 127664292:(0,[[131,114,361,633]]),
 29173293:(0,[[129,163,369,773]]),
 52763336:(0,[[153,36,322,554]]),
 8557413:(0,[[50,43,429,862]]),
 203314563:(0,[[149,44,343,539]]),
 146227067:(0,[[147,319,185,405]]),
}
linked='statue/geo-3084637'
outdoor='6b02e51ef0c76196f40178d5f1886af3ba3352a34ebb40e1928d803868766e3d'

def build():
    rows=acquire()
    require([r['source']['id'] for r in rows]==ids and set(ids)==set(boxes)|{8346330},'missing photos')
    names=CLASSES['statue']
    require(names==['Statue','BronzeBeast'],'class order')
    frames,inputs=[],{}
    coverage=inventory(base,inputs,{},frames,development_725,fingerprint)
    extend(coverage,inputs,frames,fingerprint)
    old,=[t for t in frames if t['key']==linked]
    ref=json.loads(pinned(Path('TrainingData/statue-outdoor-20261217.json'),outdoor))['records'][11]
    require(ref['image_id']=='geo-3084637' and ref['caption']=="Hereford's High Town bull" and old['split']=='train',linked)
    for name,pin in prior.items():
        for t in json.loads(pinned(reports/name/'binding.json',pin))['records']:
            key=str(t['source']['id'])
            raw=pinned(root/name/(key+'.jpg'),t['sha256'])
            frames.append(fingerprint(raw,key,key,name))
    require(len(frames)==847,'inventory')
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as archive:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            key='statue/commons-'+str(i)
            r.update(key=key,group=key,split=None)
            if i==35617038:
                r.update(group=old['group'],keep_with=linked,allowed_sides=['train'])
            fp=fingerprint(raw,key,r['group'],'garden')
            for t in frames:
                require(not match(fp,t),(key,t['key']))
                pairs[t['split']]+=1
            frames.append(fp)
            if i not in boxes:
                r.update(status='hold',reason='El Toro material not confirmed in the photo description.')
                continue
            cls,rects=boxes[i]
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
    require(sum(pairs.values())==847*14+91,'comparisons')
    with ZipFile(BytesIO(stream.getvalue())) as z:
        require(len(z.namelist())==13 and z.testzip() is None,'archive')
        for r in rows:
            if r['status']=='hold':continue
            b=z.read(r['member'])
            require(sha(b)==r['label'],r['key'])
            for (c,*xy),(k,rect) in zip(decode(b,'statue',r['size']),r['gt'],strict=True):
                require(c==k and max(abs(x-y) for x,y in zip(xy,rect,strict=True))<1e-5,r['key'])
    doc=dict(records=rows,inputs=inputs,prior=prior,outdoor=outdoor,pairs=pairs,classes=names,
             labels=sha(stream.getvalue()),split=None,training_approved=False,independent_review_verified=False)
    out.mkdir(exist_ok=True)
    save(out/'labels.zip',stream.getvalue())
    save(out/'binding.json',canonical(doc))
    print(sum(r['bytes'] for r in rows),pairs,sha(canonical(doc)),doc['labels'],old['group'])
if __name__=='__main__':build()
