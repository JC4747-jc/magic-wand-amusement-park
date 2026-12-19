"""Local annotations, no image redistribution. Keep shared scenes together."""
from collect_room_couch import dest,out,coverage,aliases,pinned,json,sha,canonical,save,require,CLASSES
from review_bug_confusers import parse
from zipfile import ZipFile,ZipInfo
from io import BytesIO
from PIL import Image,ImageDraw
from collections import defaultdict
edits={
 0: {'room':[(1,0,48,1024,765)]},
 6: {'room':[(1,608,379,1024,768)]},
 8: {'room':[(0,378,407,516,552),(1,40,453,406,683),(1,543,416,809,644)],
     'plant':[(0,507,364,584,509),(0,726,253,1024,683)]},
 9: {'room':[(1,0,84,1024,680)]}}
notes=[
 '抱枕遮挡，左、右、下截断，检查座宽。',
 '人物遮挡且只见靠背与局部座面，暂缓。',
 '逆光，单座与双座不清，暂缓。',
 '人物遮挡，左侧脚凳与转角组合边界不明，暂缓。',
 '右侧床与镜像重复，左侧单座或沙发未定，暂缓。',
 '前景仅见浅色平面，不能确认沙发，暂缓。',
 '右侧花布长沙发。低茶几不计餐桌，左侧临时置物台用途需复核。',
 '仅见花布背面，形态不够确定，暂缓。',
 '逆光。中间单人扶手椅改为椅子，左右各补一张沙发。茶几不标。室内两盆，右侧多茎同盆，排除窗外绿化。',
 '浅色沙发与抱枕同色，左下桌面遮挡，左右和下沿截断。']
def grouped(rows):
    parent=list(range(len(rows)))
    def find(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    seen={}
    for i,r in enumerate(rows):
        for a in aliases([r['source']]):
            j=seen.setdefault(a,i)
            parent[find(i)]=find(j)
    groups=defaultdict(list)
    for i,r in enumerate(rows):groups[find(i)].append(r)
    splits={}
    for profile,names in CLASSES.items():
        for split in ['train','valid']:
            buckets=[[r for r in g if r['profile']==profile and r['split']==split] for g in groups.values()]
            splits[profile+'/'+split]={c:sum(any(n==c for r in b for n,_ in r['gt']) for b in buckets) for c in names}
    return dict(sourceComponents=len(groups),classGroups=splits,
        trainValidHits=[[r['key'] for r in g] for g in groups.values() if {'train','valid'}<={r['split'] for r in g}])
def build():
    queue=coverage()
    save(out/'groups.json',canonical(grouped(queue)))
    doc=json.loads(pinned(dest/'intake.json','7da00298592a4312d4144d8427f8de63ff92b51c242c5c265ded6cebd03f9baa'))
    labels=BytesIO()
    sheets=[]
    report=[]
    with ZipFile(labels,'w') as z:
        for i,r in enumerate(doc['records']):
            item=dict(index=i,image=r['sha256'],note=notes[i],status='hold')
            report.append(item)
            if i not in edits:continue
            item.update(source=r,status='candidate',targets={})
            k=r['key']
            raw=pinned(dest/(k+'.jpg'),r['sha256'])
            w,h=r['size']
            with Image.open(BytesIO(raw)) as src:im=src.convert('RGB')
            draw=ImageDraw.Draw(im)
            for profile,boxes in edits[i].items():
                lines=[]
                gt=[]
                for j,(c,x,y,X,Y) in enumerate(boxes):
                    require(0<=x<X<=w and 0<=y<Y<=h,k)
                    name=CLASSES[profile][c]
                    gt.append([name,[x,y,X,Y]])
                    lines.append(f'{c} {(x+X)/(2*w):.9f} {(y+Y)/(2*h):.9f} {(X-x)/w:.9f} {(Y-y)/h:.9f}')
                    color={'chair':'#ffb637','couch':'#00edf9','PottedPlant':'#83ff45'}[name]
                    draw.rectangle((x,y,X-1,Y-1),outline=color,width=4)
                    draw.text((x+5,y+4),name,fill=color,stroke_width=2,stroke_fill='black',font_size=22)
                b=('\n'.join(lines)+'\n').encode()
                require(parse(b,CLASSES[profile],[w,h])==gt,k)
                member=profile+'/labels/'+k+'.txt'
                z.writestr(ZipInfo(member),b)
                item['targets'][profile]=dict(gt=gt,label=sha(b),member=member)
            im.thumbnail((576,432))
            sheets.append(im)
    sheet=Image.new('RGB',(1152,864),'#252525')
    for i,im in enumerate(sheets):sheet.paste(im,(576*(i%2),432*(i//2)))
    buf=BytesIO()
    sheet.save(buf,'JPEG',quality=94)
    save(dest/'boxes.jpg',buf.getvalue())
    save(out/'labels.zip',labels.getvalue())
    save(out/'binding.json',canonical(dict(approved=False,sourcePins=doc['pins'],records=report,
        sheet=sha(buf.getvalue()),labels=sha(labels.getvalue()))))
if __name__=='__main__':build()
