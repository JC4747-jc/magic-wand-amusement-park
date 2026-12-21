"""Review visible whole trees. Never turn unresolved photographs into empty labels."""
from tree_saplings import acquire,folder,ids,root,prior,Path,pinned,json
from label_tree_meadow import (fingerprint,match,save,canonical,sha,verify,CLASSES,
    Image,ImageDraw,BytesIO,ZipFile,ZipInfo,Counter,reports)
from six786 import screen,target
from legacy45 import extend
out=reports/folder.name
boxes={
    180772202:([166,35,340,514],'Bare tree above the watering bag. Bag excluded.'),
    203400277:([60,56,430,614],'Grass and needles around the visible base. Right trunk excluded.'),
    7439457:([78,39,405,578],'Longleaf pine against tree trunks. Lower needles merge with grass. Check lower edge.'),
    12287197:([102,89,285,320],'Sapling emerging through bracken. No inferred root below ferns. Rear tree cropped.'),
}
holds={
    31628533:'Detail of needles with crown and trunk cropped.',
    195588752:'Overlapping cottonwoods, individual boundaries uncertain.',
    126026278:'Nearly buried in sand.',
    122982864:'Overlapping cropped trees.',
    9719748:'Base behind boulders, tree outline uncertain.',
    114988800:'Upper shoot cropped and lower shoots overlapping the trunk.',
    124717950:'Multiple supported saplings with overlapping crowns.',
    10746033:'Dense rows of guards, individual saplings unclear.',
    9329302:'Multiple overlapping spruces with clipped crowns or bases.',
    32913617:'Tiny seedling on stump, not clearly a whole tree target.',
    90136991:'Bark detail.',
    111222047:'Shoot not separable from grass and branches.'
}
def build():
    assert __debug__
    rows=acquire()
    assert [r['source']['id'] for r in rows]==ids and set(ids)==boxes.keys()|holds.keys() and not boxes.keys()&holds.keys()
    frames,inputs=[],{}
    screen(target.parent,inputs,{},frames,fingerprint)
    extend(inputs,frames,fingerprint)
    for batch,pin in [('bronze-animals',prior['bronze-animals']),('indoor-mix','fa3142235798b74e06c034bc0774fa865af550a1c7fcdd45729354d3ce5d1703')]:
        name=batch+'-20261219'
        inputs[name+'/binding.json']=pin
        for t in json.loads(pinned(reports/name/'binding.json',pin))['records']:
            raw=pinned(root/name/(str(t['source']['id'])+'.jpg'),t['sha256'])
            frames.append(fingerprint(raw,t['key'],t['group'],batch))
    assert len(frames)==939
    plan='tree-replay-20261221/plan.json'
    inputs[plan]='7791e0a80c8632fa37b8e09036606066717d3a8afde1f78cd5724dd7085e2114'
    for t in json.loads(pinned(reports/plan,inputs[plan]))['diagnostic_images'][88:106]:
        frames.append(fingerprint(pinned(Path(t['source_path']),t['sha256']),t['image_id'],t['split'],'diagnostic'))
    assert len(frames)==957
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as archive:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            key='tree/commons-'+str(i)
            r.update(key=key,group=key,split=None)
            fp=fingerprint(raw,key,key,'new')
            for t in frames:
                assert not match(fp,t),(key,t['key'])
                pairs[t['split']]+=1
            frames.append(fp)
            if i in holds:
                r.update(status='hold',reason=holds[i])
                continue
            box,note=boxes[i]
            x,y,X,Y=box
            w,h=r['size']
            assert 0<=x<X<=w and 0<=y<Y<=h and CLASSES['tree']==['Tree']
            label=('0 '+' '.join(format(v,'.17g') for v in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h))+'\n').encode()
            gt=[['Tree',box]]
            verify(label,dict(profile='tree',gt=gt,size=r['size']))
            member=f'tree/labels/commons-{i}.txt'
            archive.writestr(ZipInfo(member),label)
            im=Image.open(BytesIO(raw)).convert('RGB')
            ImageDraw.Draw(im).rectangle((x,y,X-1,Y-1),outline='#ff00dd',width=2)
            buf=BytesIO()
            im.save(buf,format='PNG')
            save(folder/f'check-{i}.png',buf.getvalue())
            r.update(status='pending-review',gt=gt,label=sha(label),member=member,overlay=sha(buf.getvalue()),note=note)
    assert sum(pairs.values())==957*16+120
    with ZipFile(BytesIO(stream.getvalue())) as archive:
        assert len(archive.namelist())==len(boxes)
        for r in rows:
            if 'member' in r:
                label=archive.read(r['member'])
                assert sha(label)==r['label']
                verify(label,dict(profile='tree',gt=r['gt'],size=r['size']))
    doc=dict(source='80ca99c43890d6eef16c51d864ee59eda4ce2bd0',records=rows,inputs=inputs,pairs=pairs,blindHashes=110,classes=CLASSES['tree'],
             split=None,training_approved=False,independent_review_verified=False,labels=sha(stream.getvalue()))
    out.mkdir(exist_ok=True)
    save(out/'labels.zip',stream.getvalue())
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['labels'])
if __name__=='__main__':build()
