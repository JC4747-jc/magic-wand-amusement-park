from select_roach_distance import *
from collections import Counter
from math import isclose
coords=[[240,537,323,684],[455,331,568,441],[290,613,420,759],[194,439,328,559],[],[202,355,337,478],[300,440,411,547],[46,298,291,461],[122,465,278,630],[]]
notes=[
  "粗糙地面，排除向下延伸的两条触角，核对右侧足尖。",
  "暗处反光地砖，腹面朝上，区分右侧触角和卷足。",
  "卵石路面，足端与石缝交叠，排除右侧烟头。",
  "灰色砖缝，保留左侧上下后足，排除右上方细触角。",
  "暗影与足部混叠，低清画面暂缓。",
  "手旁地面，核对左下前足、右上后足，排除触角及白线。",
  "路边水泥地，核对左后足与下方足尖。",
  "纸盒折边，核对左侧后足、下缘前足和阴影，排除长触角。",
  "白色竖框，排除向左上的触角和左足投影。",
  "树皮强光与足影交错，末端难辨，暂缓。"
]
boxes={i:('bugs',[(0,*v)]) for i,v in enumerate(coords) if v}

def build():
    selected=full(selection)
    require(sha(canonical(selected))=='53fc27c768874f8bc84e376537a0c3cb98ae7bb74090e965c675bcc606f5bc91','photos')
    doc=json.loads(pinned(dest/'all-screen.json','675d624235e8f309ee8f377f836c367ebfa59d52551bcd0816ba55989cb2c8dc'))
    require(len(doc['records'])==64 and len(notes)==len(coords)==len(selected),'counts')
    doc['records']=selected
    records=[]
    seen=set()
    buf=io.BytesIO()
    sheet=Image.new('RGB',(1120,4*410),'#19202b')
    with ZipFile(buf,'w') as z:
        for i,(r,note) in enumerate(zip(doc['records'],notes,strict=True)):
            k=r['key']
            require(r['license']=='https://creativecommons.org/publicdomain/zero/1.0/' and r['author'],k)
            require(not tags(r)&seen and min(r['distance'],r['fullDistance'])>7,k)
            seen.update(tags(r))
            x=dict(index=i,screenIndex=r["index"],image=r['sha256'],key=k,note=note,status='hold')
            records.append(x)
            if i not in boxes:continue
            profile,targets=boxes[i]
            w,h=r['size']
            with Image.open(io.BytesIO(pinned(dest/(k+'.jpg'),r['sha256']))) as src:im=src.convert('RGB')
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
    sides={}
    small=[]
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
    require(counts=={'Cockroach':8},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,small=small,heldReview=8,unlabelled=2,short640=sides,
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts,small)
if __name__=='__main__':
    build()
    check()






