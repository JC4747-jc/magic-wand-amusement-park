"""Render the exact 94 development training rows, excluding validation and blind images."""
from dining_fit import prepare_dining, Path, root, digest, require, pinned, json, Image, ROOT, canonical, save
from PIL import ImageDraw
from collections import Counter

folder=root/'room-label-audit-20261219'
report=ROOT/'Reports'/folder.name

def inventory():
    data,names,meta=prepare_dining('room')
    require(meta['dev_sha256']=='ea75e3b3970cf4354389db50e98a49d9e3795949a5fd33d11e4d876158f931b6','dataset')
    paths=sorted(p for src in json.loads(data.read_bytes())['train']
                 for p in (data.parent/src).resolve().iterdir())
    require(len(paths)==len(set(p.stem for p in paths))==94,'train')
    return paths,names,meta

def build():
    paths,names,meta=inventory()
    counts=Counter()
    rows=[]
    sheets={}
    for index,p in enumerate(paths):
        if index%24==0: sheet=Image.new('RGB',(960,1080),'#13151a')
        label=p.parent.parent/'labels'/(p.stem+'.txt')
        boxes=[]
        with Image.open(p) as raw:
            im=raw.convert('RGB')
            im.thumbnail((236,158),Image.Resampling.LANCZOS)
            w,h=im.size
            draw=ImageDraw.Draw(im)
            for line in label.read_text().splitlines():
                c,x,y,u,v=map(float,line.split())
                n=names[int(c)]
                counts[n]+=1
                boxes.append([n,x,y,u,v])
                draw.rectangle(((x-u/2)*(w-1),(y-v/2)*(h-1),(x+u/2)*(w-1),(y+v/2)*(h-1)),
                               outline=['cyan','#ff4670','yellow','#66ff44'][int(c)])
        x,y=index%4*240,index%24//4*180
        sheet.paste(im,(x,y))
        ImageDraw.Draw(sheet).text((x,y+158),str(index)+' '+p.stem,fill='white')
        rows.append(dict(key=p.stem,image=digest(p),label=digest(label),boxes=boxes))
        if index%24==23 or index==len(paths)-1:
            folder.mkdir(exist_ok=True)
            f=folder/f'sheet-{index//24}.png'
            sheet.save(f)
            sheets[f.name]=digest(f)
    require(counts==meta['profiles']['room']['train']['classes'],'classes')
    doc=dict(input=meta['dev_sha256'],counts=counts,rows=rows,sheets=sheets)
    save(report/'inventory.json',canonical(doc))
    print(counts,digest(report/'inventory.json'))
if __name__=='__main__':build()
