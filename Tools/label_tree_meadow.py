"""Whole-tree labels on original pixels, no blind photos or predictions."""
from tree_meadow import acquire,folder,selected,blind
from sofa_field import pinned,require,save,canonical,sha,verify,CLASSES,Image,ImageDraw,BytesIO
from picf_inventory import inventory,reports
from picf_bug_candidates import extend
from audit_picf_groups import development_725,fingerprint,match
from chair_review import base
from zipfile import ZipFile,ZipInfo
from collections import Counter

boxes={
 149404698:[139,15,473,304],
 48566841:[127,183,164,218],
 53887225:[70,47,339,265],
 21214267:[150,76,293,239],
 28146590:[103,275,357,482],
 53741821:[120,60,375,309],
 52871594:[111,118,263,305],
 48782833:[23,57,474,353],
 201811246:[174,6,405,284],
}
holds={
 107561365:'Two intertwined crowns cut at both sides, individual boundaries ambiguous.',
 58891982:'Lower branches blend with the continuous wooded background.',
 52366499:'Top and right tips touch the image edge with missing outer crown.',
}
out=reports/folder.name

def build():
    rows=acquire()
    require([r['source']['id'] for r in rows]==selected and set(selected)==boxes.keys()|holds.keys()
            and not boxes.keys()&holds.keys(),'membership')
    inputs,frames={},[]
    coverage=inventory(base,inputs,{},frames,development_725,fingerprint)
    extend(coverage,inputs,frames,fingerprint)
    require(inputs['bugs34']=='80dbfba2a8aff08f436662a6a29385e6d810ff9bd88ac62d7a5b03a5ae1a7eee','candidate drift')
    pairs=Counter()
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for r in rows:
            i=r['source']['id']
            raw=pinned(folder/f'{i}.jpg',r['sha256'])
            require(r['sha256'] not in blind and r['source']['profile']=='tree',i)
            fp=fingerprint(raw,'tree/commons-'+str(i),r['source']['author'],'new')
            for t in frames:
                require(not match(fp,t),(i,t['key']))
                pairs[t['split']]+=1
            frames.append(fp)
            if i in holds:
                r.update(status='hold',reason=holds[i])
                continue
            im=Image.open(BytesIO(raw)).convert('RGB')
            w,h=im.size
            x,y,X,Y=boxes[i]
            require(0<=x<X<=w and 0<=y<Y<=h and CLASSES['tree']==['Tree'],i)
            values=((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)
            label=('0 '+' '.join(format(v,'.17g') for v in values)+'\n').encode()
            gt=[['Tree',boxes[i]]]
            verify(label,dict(profile='tree',gt=gt,size=r['size']))
            member=f'tree/labels/commons-{i}.txt'
            z.writestr(ZipInfo(member),label)
            ImageDraw.Draw(im).rectangle((x,y,X-1,Y-1),outline='#ff00dd',width=1)
            buf=BytesIO()
            im.save(buf,format='PNG')
            save(folder/f'check-{i}.png',buf.getvalue())
            r.update(status='pending-review',gt=gt,label=sha(label),member=member,overlay=sha(buf.getvalue()))
    require(sum(pairs.values())==828*12+66,'comparison count')
    doc=dict(records=rows,inputs=inputs,pairs=pairs,blindHashes=len(blind),classes=CLASSES['tree'],
             split=None,training_approved=False,independent_review_verified=False,labels=sha(stream.getvalue()))
    out.mkdir(exist_ok=True)
    save(out/'labels.zip',stream.getvalue())
    save(out/'binding.json',canonical(doc))
    print(sum(t['bytes'] for t in rows),pairs,sha(canonical(doc)),doc['labels'])
if __name__=='__main__':build()
