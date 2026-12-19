"""Development candidates in original pixel coordinates. No implicit negatives."""
from collect_tiny_invertebrates import dest,pinned,sha,require,json,Image,io,Path
from review_context import save,canonical
from audit_review_sources import aliases
out=Path('Reports')/dest.name
def tags(r):return aliases([r['group'],r['author'],r['source_page']])
from PIL import ImageDraw
from review_bug_confusers import CLASSES,parse
from zipfile import ZipFile,ZipInfo
from collections import Counter
from math import isclose

coords={
 0:(229,183,655,803),2:(109,111,534,864),3:(23,15,732,1021),
 5:(163,93,1024,600),7:(211,223,767,403),8:(142,208,670,604),
 10:(125,190,643,709),11:(18,276,517,606),12:(223,275,550,605)}
boxes={i:('bugs',[(1,*v)]) for i,v in coords.items()}
notes=[
 '纹理墙上单蛛。核对左侧折足和下方足端。',
 '多足跨越画面边缘，暂缓。',
 '浅墙同色细足，排除右侧投影，核对顶端。',
 '上下两端接近画面边界，核对左下细足。',
 '与捕食物、投影重叠，足端出画。',
 '白墙低对比，右侧足触边，排除投影。',
 '暗角内多条蛛丝与足端相接，边界不明。',
 '侧面姿态，左侧贴网足与右后足末端待核。',
 '石缝与蛛足颜色接近，排除岩石裂纹。',
 '木片和网遮挡多足，暂缓。',
 '浅灰背景，按八足外缘，排除光晕。',
 '网边失焦，核对上方足端和下部阴影。',
 '侧光墙面，排除左下足影，核对下端触点。']
def build():
    doc=json.loads(pinned(dest/'acquisition.json','ce92995bf7fdfdb74b5e1aba35382011ffbdd8b22bfe4644e744718fea0c14e7'))
    records=[]
    seen=set()
    buf=io.BytesIO()
    sheet=Image.new('RGB',(1120,5*410),'#19202b')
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
    require(counts=={'Spider':9},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,small=small,heldReview=9,unlabelled=4,
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts,small)
if __name__=='__main__':
    build()
    check()




