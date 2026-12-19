"""Local annotations for review only. No training or test writes."""
from indoor_hard import pool,signature,aliases,pinned,guard,sha,Image,ImageDraw,BytesIO,Path,json,canonical,save,root,out,url2pathname,urlsplit,require
from materialize_six_candidates import CLASSES,verify
from zipfile import ZipFile,ZipInfo
from collections import Counter
edits={
81976269:dict(room=[(0,48,237,83,328),(0,77,248,113,349),(0,103,257,156,373),(0,147,266,245,374),
 (0,218,223,235,245),(0,247,226,271,248),(0,291,230,321,254),(0,346,235,382,264),(3,72,232,407,374)]),
41713321:dict(room=[(0,0,154,223,373),(0,104,90,180,167),(0,203,77,257,139),(0,365,57,428,118),
 (0,247,113,437,373),(0,408,84,500,330),(3,81,104,452,373)]),
116083538:dict(room=[(0,241,385,333,587),(0,271,371,298,427),(0,332,402,461,610),(0,436,377,454,417),(3,261,387,440,620)]),
61212564:dict(room=[(0,75,384,220,631),(0,235,382,367,631),(0,84,315,123,393),
 (0,347,312,390,462),(0,165,288,220,335),(0,260,286,316,332),(3,91,325,366,559)]),
112436286:dict(room=[(0,104,181,199,325),(0,185,184,274,331),(0,245,196,341,357),
 (0,188,155,231,176),(0,234,153,281,177),(0,324,159,401,285),(3,121,168,388,319)]),
104812612:dict(room=[(0,4,333,95,433),(0,50,359,164,440),(1,157,303,388,410),(3,0,351,96,434)],
 plant=[(0,309,188,399,450),(0,183,277,228,309)]),
112895722:dict(room=[(0,67,471,195,667),(0,174,425,230,480),(0,229,401,276,449),
 (0,269,383,308,418),(0,151,622,252,667),(3,64,386,500,667)]),
45930387:dict(plant=[(0,105,64,863,720),(0,864,293,931,382)])}
notes={
81976269:'远侧四把只露椅背，烛台遮挡第二把。',41713321:'六椅，后柜边缘疑似另一把椅子待查。',116083538:'右后椅背窄，桌下椅腿归属待核。',
61212564:'后侧两把与深色橱柜低对比。',112436286:'前排三把，后排两把，右侧一把。只审家具，窗旁多盆叶片边界待分。',
104812612:'家具和盆栽共用一图，左侧圆桌用途与电视柜上小盆待核。',
112895722:'底边局部座面是否独立待核，吊灯不标。',45930387:'前景针叶盆栽及右后小盆。'}
def build():
    candidates,rows=pool()
    known=[]
    for i,r in enumerate(rows.values()):
        if i%30==0:guard()
        known.append(signature(pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image'])))
    require(len(known)==757,'scope')
    records=[]
    used=set()
    counts=Counter()
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for idx,(key,profiles) in enumerate(edits.items()):
            r=next(t for t in candidates if t['id']==key)
            raw=pinned(Path(r['path']),r['sha256'])
            who=aliases([r['author'],r['source_page'],r['sha256']])
            require(not who&used and r['license'].rstrip('/')=='https://creativecommons.org/licenses/by-sa/4.0',key)
            used.update(who)
            sig=signature(raw)
            dist=min((v^w).bit_count() for v in sig for g in known for w in g)
            require(dist>7,key)
            known.append(sig)
            im=Image.open(BytesIO(raw))
            w,h=r['size']
            require(im.size==(w,h) and im.getexif().get(274,1)==1,key)
            im=im.convert('RGB')
            dr=ImageDraw.Draw(im)
            targets={}
            group='commons-'+str(key)
            for profile,boxes in profiles.items():
                lines=[]
                gt=[]
                for i,(c,x,y,X,Y) in enumerate(boxes):
                    require(0<=x<X<=w and 0<=y<Y<=h,key)
                    name=CLASSES[profile][c]
                    counts[name]+=1
                    gt.append([name,[x,y,X,Y]])
                    lines.append(f'{c} {(x+X)/(2*w):.17g} {(y+Y)/(2*h):.17g} {(X-x)/w:.17g} {(Y-y)/h:.17g}')
                    color={'chair':'orange','dining table':'cyan','PottedPlant':'lime','couch':'magenta'}[name]
                    dr.rectangle((x,y,X-1,Y-1),outline=color,width=2)
                    dr.text((x+2,y+1),str(i+1),fill=color,stroke_width=1,stroke_fill='black')
                label=('\n'.join(lines)+'\n').encode()
                verify(label,dict(size=[w,h],profile=profile,gt=gt))
                member=profile+'/labels/'+group+'.txt'
                z.writestr(ZipInfo(member),label)
                targets[profile]=dict(gt=gt,member=member,label=sha(label))
            im.thumbnail((500,667))
            im.save(root/f'indoor-box-{idx}.jpg',quality=95)
            records.append(dict(group=group,source=r,distance=dist,targets=targets,note=notes[key],status='held'))
    save(out/'labels.zip',buf.getvalue())
    save(out/'binding.json',canonical(dict(records=records,labels=sha(buf.getvalue()),counts=dict(counts),approved=False)))
    print(counts)
if __name__=='__main__':build()
