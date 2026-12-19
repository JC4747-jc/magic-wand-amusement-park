"""Development candidates in original pixel coordinates. No implicit negatives."""
from collect_germanica import root,tags,pinned,sha,require,json,Image,io,Path
from review_context import save,canonical
from review_legs import reserved_sources as prior, signature, guard
dest=root/'roach-field-20261219'
out=Path('Reports')/dest.name
from PIL import ImageDraw
from review_bug_confusers import CLASSES,parse
from zipfile import ZipFile,ZipInfo
from collections import Counter
from math import isclose

coords=[[298,285,664,789],[209,276,593,594],[],[310,295,528,534],[],[207,154,437,501],[365,47,714,595],[297,239,810,642],[],[],[304,217,772,635],[158,266,367,558],[],[228,338,380,581],[],[133,414,382,604],[376,398,603,616],[333,403,405,471]]
boxes={i:('bugs',[(0,*v)]) for i,v in enumerate(coords) if v}
notes=[
  "浅色地面近景，保留右后足到黑边，左上长触角和投影排除。",
  "白色平面轻微虚焦，复核右上与下方足尖。",
  "展翅特写，疑有断肢，足部边界不清。",
  "透明袋上腹面朝上，核对右下后足，排除长触角。",
  "指尖隔袋近摄，反光与卵鞘遮挡右侧足。",
  "蓝色背景，排除向上触角，保留右侧足端。",
  "墙缝若虫，排除触角与阴影，核查上缘后足。",
  "玻璃器皿内，排除反射及短触角，核查右上足尖。",
  "特写左后足截断，占幅过大。",
  "石面微距，左侧肢体收拢难辨，暂缓。",
  "白色纹理墙上若虫，左前足和触角相交，核查顶端足尖。",
  "暗光地面个体，排除向下延伸的长触角及右侧暗影。",
  "残缺虫体与断肢分离，隔离。",
  "置物架白色物体上，排除玻璃反射及向右下延伸的触角。",
  "足部与沥青暗影融合，暂缓。",
  "浅灰粗糙地面，左侧两条长触角排除，留意右方与下方足端。",
  "石子草丛交界，核查右后足与草叶分界，排除投影。",
  "地砖缝边，左侧两条细长触角排除，前足与右后足要完整。"
]
def build():
    dest.mkdir(exist_ok=True)
    doc=dict(queries=[],records=[])
    for folder,pin in [('germanica-20261219','4840408acfb779656896258f8d38f7dd83a0e6e7ba80b233ff7acbf48366e31e'),('americana-20261219','14be6f183c19820281ee50be6aeee77080750344a302bd938c0cc13e6acbb165'),('tile-20261219','e613039b275cc47441dd506f205ffd6d1492654ddbcc99cf0503ab4fbb03cdbe')]:
        batch=json.loads(pinned(root/folder/'acquisition.json',pin))
        if batch['queries'][0] not in doc['queries']:doc['queries'].extend(batch['queries'])
        doc['records'].extend(dict(r,folder=folder) for r in batch['records'])
    require(len(coords)==len(notes),'alignment')
    records=[]
    seen=set()
    buf=io.BytesIO()
    sheet=Image.new('RGB',(1120,((len(boxes)+1)//2)*410),'#19202b')
    with ZipFile(buf,'w') as z:
        for i,(r,note) in enumerate(zip(doc['records'],notes,strict=True)):
            k=r['key']
            require(r['license']=='https://creativecommons.org/publicdomain/zero/1.0/' and r['attribution'],k)
            require(not tags(r)&seen and r['distance']>7,k)
            seen.update(tags(r))
            x=dict(index=i,image=r['sha256'],key=k,note=note,status='hold')
            records.append(x)
            if i not in boxes:continue
            profile,targets=boxes[i]
            w,h=r['size']
            with Image.open(io.BytesIO(pinned(root/r['folder']/(k+'.jpg'),r['sha256']))) as src:im=src.convert('RGB')
            require(im.size==(w,h),k)
            draw=ImageDraw.Draw(im)
            gt=[]
            lines=[]
            for j,(c,l,t,R,B) in enumerate(targets):
                require(0<=l<R<=w and 0<=t<B<=h,k)
                name=CLASSES[profile][c]
                gt.append([name,[l,t,R,B]])
                lines.append(f'{c} {(l+R)/(2*w):.9f} {(t+B)/(2*h):.9f} {(R-l)/w:.9f} {(B-t)/h:.9f}')
                color=('#ffe043' if c==3 else ['#56ebff','#fb93ff','#8bff6a'][j%3])
                draw.rectangle((l,t,R-1,B-1),outline=color,width=3)
                draw.text((l+2,t+1),str(j+1),font_size=20,fill=color,stroke_width=2,stroke_fill='black')
            raw=('\n'.join(lines)+'\n').encode()
            require(parse(raw,CLASSES[profile],[w,h])==gt,k)
            member=profile+'/labels/'+k+'.txt'
            z.writestr(ZipInfo(member),raw)
            x.update(source=r,profile=profile,gt=gt,label=sha(raw),member=member,status='held-review')
            im.thumbnail((554,400))
            pos=list(boxes).index(i)
            sheet.paste(im,(560*(pos%2),410*(pos//2)))
    preview=io.BytesIO()
    sheet.save(preview,'JPEG',quality=94)
    save(dest/'preview.jpg',preview.getvalue())
    save(out/'labels.zip',buf.getvalue())
    save(out/'binding.json',canonical(dict(approved=False,sourcePins=doc['queries'],records=records,
        sheet=sha(preview.getvalue()),labels=sha(buf.getvalue()))))

def check():
    meta=json.loads((out/'binding.json').read_bytes())
    pinned(dest/'preview.jpg',meta['sheet'])
    counts=Counter()
    small=[]
    sides={}
    with ZipFile(io.BytesIO(pinned(out/'labels.zip',meta['labels']))) as z:
        require(z.testzip() is None and sorted(z.namelist())==sorted(x['member'] for x in meta['records'] if 'member' in x),'inventory')
        for x in meta['records']:
            if x['status']=='hold':
                require('member' not in x,'hold')
                continue
            w,h=x['source']['size']
            raw=z.read(x['member'])
            require(raw and sha(raw)==x['label'],'label')
            for line,(name,box) in zip(raw.splitlines(),x['gt'],strict=True):
                c,u,v,a,b=map(float,line.split())
                require(c=={'Cockroach':0}[name],'class')
                coords=[(u-a/2)*w,(v-b/2)*h,(u+a/2)*w,(v+b/2)*h]
                require(all(isclose(s,t,abs_tol=.00001) for s,t in zip(coords,box,strict=True)),'roundtrip')
                counts[name]+=1
                side=min(box[2]-box[0],box[3]-box[1])*640/max(w,h)
                sides[x["key"]]=side
                if side<32:small.append([x['key'],name,side])
    require(counts=={'Cockroach':len(boxes)},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,small=small,short640=sides,heldReview=len(boxes),unlabelled=len(notes)-len(boxes),
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts,small)
def reserved_sources():
    seen,known=prior()
    rows=json.loads(pinned(out/'binding.json','3eb5e71b2684c18f14b9821c6baea473b10671ce71a27d4ba6e862734c35a744'))['records']
    for folder,pin in [('germanica-20261219','4840408acfb779656896258f8d38f7dd83a0e6e7ba80b233ff7acbf48366e31e'),
                       ('americana-20261219','14be6f183c19820281ee50be6aeee77080750344a302bd938c0cc13e6acbb165'),
                       ('tile-20261219','e613039b275cc47441dd506f205ffd6d1492654ddbcc99cf0503ab4fbb03cdbe')]:
        for r in json.loads(pinned(root/folder/'acquisition.json',pin))['records']:
            guard()
            row=rows.pop(0)
            require(row['key']==r['key'] and row['image']==r['sha256'],r['key'])
            sig=signature(pinned(root/folder/(r['key']+'.jpg'),r['sha256']))
            distance=min((x^y).bit_count() for x in sig for group in known for y in group)
            require(distance==r['distance'] and distance>7 and not tags(r)&seen,r['key'])
            seen.update(tags(r))
            known.append(sig)
    require(not rows and len(known)==874,'coverage')
    return seen,known

if __name__=='__main__':
    build()
    check()
    reserved_sources()






