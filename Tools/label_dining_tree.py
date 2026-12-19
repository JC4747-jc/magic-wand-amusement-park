"""Development candidates in original pixel coordinates. No implicit negatives."""
from collect_dining_tree import dest,out,pinned,sha,canonical,save,require,json,Image,io,tags
from PIL import ImageDraw
from review_bug_confusers import CLASSES,parse
from zipfile import ZipFile,ZipInfo
from collections import Counter
from math import isclose

# Visible extents. Furniture in the inset is a depiction, not a second room.
boxes={
 0:('room',[(3,144,381,887,636),(0,302,350,419,581),(0,485,348,597,580),
           (0,655,350,772,579),(0,883,359,1024,619)]),
 1:('room',[(3,536,511,848,768),(3,743,412,945,564),
           (0,504,516,631,743),(0,556,572,732,768),(0,700,550,883,768),(0,684,499,773,518),
           (0,723,409,811,526),(0,776,438,873,565),(0,900,411,1013,554),(0,850,403,910,420)]),
 6:('plant',[(0,7,86,1024,718)]),
 8:('tree',[(0,94,18,329,287)]),
 9:('plant',[(0,46,39,746,1018)]),
 10:('tree',[(0,422,115,969,623)]),
 11:('tree',[(0,228,63,608,562)])}
notes=[
 '伸缩桌含抬起的桌板，后排三椅与右侧一椅。左上角嵌图不重复标。商品合成场景，禁止作真实采集验收。',
 '两张圆桌各四椅。近桌蓝椅和远桌红椅仅见靠背，检查交叉椅腿。活动桌用途待定，隔离复核。',
 '密集餐厅深处桌缘相接，卡座与单椅不清，未写整图标签。',
 '墙后夜景，树干不可见。',
 '庭院树干受遮挡，右侧灌木与树木难分。',
 '苔球栽培，无可辨花盆，暂不指定类别。',
 '枝条横展，花盆右侧与底部截断。按盆栽复核。',
 '背景虚焦且受遮挡。',
 '左上窗外单树，亮窗逆光。核对左缘枝叶与根部。',
 '含花盆底脚的盆景。排除下方台板。',
 '日落剪影，主树按树冠至地平线标注，远景林带无法分株。保留水印提示。',
 '庭院夜间暖光，同冠多干，树干止于人群遮挡处。仅树模型，右侧碎枝需复核。',
 '秋千遮住树干，右侧树冠出画，后方树篱难分。',
 '岩壁多棵植株重叠，树干与灌丛不清。',
 '车体遮住中部及右侧树干。']
def build():
    doc=json.loads(pinned(dest/'screen.json','196b107924103ec0cf949eebf931449c9086d98c745ba790175cbbe879589f9d'))
    records=[]
    seen=set()
    buf=io.BytesIO()
    sheet=Image.new('RGB',(1120,4*410),'#19202b')
    with ZipFile(buf,'w') as z:
        for i,(r,note) in enumerate(zip(doc['records'],notes,strict=True)):
            k=r['key']
            require(not tags(r)&seen and r['distance']>7,k)
            seen.update(tags(r))
            x=dict(index=i,image=r['sha256'],key=k,note=note,status='hold')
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
    save(out/'binding.json',canonical(dict(approved=False,sourcePins=doc['pins'],records=records,
        sheet=sha(preview.getvalue()),labels=sha(buf.getvalue()))))

def check():
    meta=json.loads((out/'binding.json').read_bytes())
    pinned(dest/'preview.jpg',meta['sheet'])
    counts=Counter()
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
                require(c=={'chair':0,'dining table':3,'Tree':0,'PottedPlant':0}[name],'class')
                coords=[(u-a/2)*w,(v-b/2)*h,(u+a/2)*w,(v+b/2)*h]
                require(all(isclose(s,t,abs_tol=.00001) for s,t in zip(coords,box,strict=True)),'roundtrip')
                counts[name]+=1
    require(counts=={'chair':12,'dining table':3,'Tree':3,'PottedPlant':2},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,heldReview=7,unlabelled=8,
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts)
if __name__=='__main__':
    build()
    check()
