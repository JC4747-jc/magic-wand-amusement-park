"""Development candidates in original pixel coordinates. No implicit negatives."""
from collect_small_context import dest,out,pinned,sha,canonical,save,require,json,Image,io,tags
from PIL import ImageDraw
from review_bug_confusers import CLASSES,parse
from zipfile import ZipFile,ZipInfo
from collections import Counter
from math import isclose

boxes={
 0:('bugs',[(1,490,288,542,376)]),
 1:('pet',[(0,481,567,544,639)]),
 2:('pet',[(0,641,66,744,126)]),
 4:('pet',[(1,239,258,369,388),(1,723,274,779,363)]),
 5:('pet',[(1,334,418,396,518)]),
 6:('pet',[(1,282,282,495,618),(1,446,184,757,438),(1,681,90,729,212)]),
 8:('tree',[(0,512,450,553,531)])}
notes=[
 '蛛网中心的蜘蛛，露水干扰足端。只标蜘蛛，独立复核足端边界。',
 '柱子左前的猫，含向右伸出的尾巴。',
 '蓝色车顶的黑白猫，车顶遮住下部。排除天线。',
 '宣传页多图拼版，不能作为现场照片。',
 '赛道两犬，右犬背带与牵引绳交界待核。仅宠物，保留水印提示。',
 '集市阴影内棕犬，左侧被部分遮住。只标宠物。',
 '土路三犬，注意最后一只与中间犬尾相邻。远犬头部上方草丛不标。',
 '雪橇犬前后重叠，数量与肢体边界不确定。',
 '缆车立柱右侧雪坡上的树，逆光暗部，核对树梢和底部。',
 '全景剪影模糊，树与倒影不清。',
 '草坡后只露树冠且出画。']
def build():
    doc=json.loads(pinned(dest/'screen.json','5fd40b280ee15b571a088df41629ddc00c526e134c184e4a0c65f49456a25cdd'))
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
                require(c=={'Cat':0,'Dog':1,'Spider':1,'Tree':0}[name],'class')
                coords=[(u-a/2)*w,(v-b/2)*h,(u+a/2)*w,(v+b/2)*h]
                require(all(isclose(s,t,abs_tol=.00001) for s,t in zip(coords,box,strict=True)),'roundtrip')
                counts[name]+=1
                side=min(box[2]-box[0],box[3]-box[1])*640/max(w,h)
                if side<32:small.append([x['key'],name,side])
    require(counts=={'Cat':2,'Dog':6,'Tree':1,'Spider':1},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,small=small,heldReview=7,unlabelled=4,
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts,small)
if __name__=='__main__':
    build()
    check()


