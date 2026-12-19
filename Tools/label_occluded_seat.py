"""Visible extents on the public development pool, awaiting independent review."""
from collect_occluded_seat import dest,out,collect,json,Image,save,sha,canonical,pinned,require
from review_bug_confusers import CLASSES,parse
from io import BytesIO
from zipfile import ZipFile,ZipInfo
from PIL import ImageDraw
from collections import Counter

pin='ac99b85e9df60a981fb88e756e592be981dbbe8c51a2b6000d31c8a339238d25'
edits={
 1:dict(room=[(0,546,411,701,666),(0,686,389,789,451),(0,670,490,959,666),
              (0,852,467,1024,666),(3,493,416,1024,666)],
        plant=[(0,182,252,235,350),(0,306,182,413,338)]),
 5:dict(room=[(0,187,482,450,731),(0,497,423,642,501),(0,773,465,872,522)]),
 6:dict(room=[(0,178,205,405,420),(0,195,264,513,613),(0,613,232,795,497)],
        plant=[(0,151,184,215,293),(0,406,119,489,285)]),
 10:dict(plant=[(0,137,0,734,563)]),
 11:dict(plant=[(0,0,181,276,620)]),
 12:dict(plant=[(0,134,72,633,1024)])}
notes=[
 '人物与会议室桌椅同框，搁置。',
 '餐桌四椅，后排右侧仅露椅背。窗台两盆，桌面花瓶不标。远处竹子的栽培容器待核。',
 '餐馆右缘座面重叠，椅子数量不明。',
 '床边脚凳与躺椅相连关系不确定。',
 '镜面反射和人物遮挡。',
 '三把办公椅，显示器后只见蓝色椅背。异形办公桌不标餐桌。',
 '三把办公椅，左后椅被挡。两盆植物分框，排除杯子。核对交叠扶手。',
 '前景果枝与后景花盆归属不明。',
 '多盆高度交叠，部分仅见盆沿。',
 '只见叶片。',
 '窗边逆光盆景，枯木上端截断，阴影不标。',
 '自行车左方盆栽沿左边截断，叶尖与前轮交叠。',
 '白盆底部截断，右下空盆不标。',
 '菠萝植株未见盆。']

def build():
    collect(False)
    doc=json.loads(pinned(dest/'screen.json',pin))
    require(len(notes)==len(doc['records'])==14,'inventory')
    labels=BytesIO()
    sheets=[]
    report=[]
    with ZipFile(labels,'w') as z:
        for i,r in enumerate(doc['records']):
            item=dict(key=r["key"],index=i,image=r['sha256'],note=notes[i],status='hold')
            report.append(item)
            if i not in edits:continue
            item.update(source=r,status='held-review',targets={})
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
                    color={'chair':'#ffb637','dining table':'#00edf9','PottedPlant':'#83ff45'}[name]
                    draw.rectangle((x,y,X-1,Y-1),outline=color,width=4)
                    draw.text((x+5,y+4),name,fill=color,stroke_width=2,stroke_fill='black',font_size=22)
                b=('\n'.join(lines)+'\n').encode()
                require(parse(b,CLASSES[profile],[w,h])==gt,k)
                member=profile+'/labels/'+k+'.txt'
                z.writestr(ZipInfo(member),b)
                item['targets'][profile]=dict(gt=gt,label=sha(b),member=member)
            im.thumbnail((576,432))
            sheets.append(im)
    sheet=Image.new('RGB',(1152,1296),'#252525')
    for i,im in enumerate(sheets):sheet.paste(im,(576*(i%2),432*(i//2)))
    buf=BytesIO()
    sheet.save(buf,'JPEG',quality=94)
    save(dest/'boxes.jpg',buf.getvalue())
    save(out/'labels.zip',labels.getvalue())
    save(out/'binding.json',canonical(dict(approved=False,sourcePins=doc['pins'],records=report,
        sheet=sha(buf.getvalue()),labels=sha(labels.getvalue()))))

def check():
    doc=json.loads((out/'binding.json').read_bytes())
    pinned(dest/'boxes.jpg',doc['sheet'])
    counts=Counter()
    members=[]
    with ZipFile(BytesIO(pinned(out/'labels.zip',doc['labels']))) as z:
        for i,r in enumerate(doc['records']):
            if i not in edits:
                require(r['status']=='hold' and 'targets' not in r,'hold')
                continue
            require(set(r['targets'])==set(edits[i]),'profile')
            w,h=r['source']['size']
            for p,t in r['targets'].items():
                m=p+'/labels/'+r['key']+'.txt'
                members.append(m)
                raw=z.read(m)
                require(m==t['member'] and sha(raw)==t['label'],'binding')
                for line,(name,box) in zip(raw.splitlines(),t['gt'],strict=True):
                    c,x,y,a,b=map(float,line.split())
                    require(c=={'chair':0,'dining table':3,'PottedPlant':0}[name],'class')
                    coords=[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]
                    require(max(abs(v-u) for v,u in zip(coords,box))<.00001,'roundtrip')
                    counts[name]+=1
        require(sorted(z.namelist())==sorted(members) and z.testzip() is None,'zip')
    require(counts=={'chair':10,'dining table':1,'PottedPlant':7},'counts')
    save(out/'checks.json',canonical(dict(approved=False,counts=counts,heldReview=len(edits),
        unlabelled=len(notes)-len(edits),entries=len(members),screen=pin,
        binding=sha((out/'binding.json').read_bytes()))))
    print(counts)
if __name__=='__main__':
    build()
    check()
