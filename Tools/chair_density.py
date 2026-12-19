"""Inspect per-object chair errors without accessing blind or test queues."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json
from PIL import Image,ImageDraw
from score_six_boxes import iou, score
from six802 import target, pinned, save, canonical, sha, CLASSES

out=Path('Reports/chair-density-20261219')
cache=Path('.codex-tmp/yolo-training')
src=Path('Reports/six-win-compare-room802-20261219-r1/comparison.json')
doc=json.loads(pinned(src,'deadae966e1ec734694bc57bcc37c226a40641da914047861eadd26084ab88dc'))
manifest=json.loads(pinned(Path('Reports/six802-20261219/manifest.json'),'7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588'))
paths={r['key']:target.parent/r['path'] for r in manifest['records'] if r['side']=='valid'}
archive=Path('Reports/edge-chair-20261219/supplement63.zip')
assert sha(archive.read_bytes())==doc['supplement']
with ZipFile(archive) as z:
    paths.update({'room/'+r['key']:cache/r['local'] for r in json.loads(z.read('index.json'))['records'] if r['profile']=='room'})

def matched(frame,truth):
    available=set(truth)
    detections=[b for n,v,b in sorted(frame['detections'],key=lambda d:-d[1]) if n=='chair']
    for box in detections:
        overlap,index=max(((iou(box,truth[i]),i) for i in available),default=(0,None))
        if overlap>=.5:available.remove(index)
    assert len(available)==frame['counts']['chair']['fn']
    return {i:'hit' if i not in available else 'none' if not detections else
            'partial' if max(iou(b,d) for d in detections)>=.25 else 'weak' for i,b in truth.items()}

def main():
    models=doc['models']
    rows=[]
    images=[]
    for key,f in models['configured']['frames'].items():
        truth={i:b for i,(n,b) in enumerate(f['truth']) if n=='chair'}
        if not truth:continue
        status={}
        for tag,m in models.items():
            r=m['frames'][key]
            assert f['truth']==r['truth'] and f['image']==r['image']
            status[tag]=matched(r,truth)
        path=paths[key]
        pinned(path,f['image'])
        with Image.open(path) as im:
            w,h=im.size
            for i,(x,y,X,Y) in truth.items():
                rows.append(dict(key=key,index=i,split=f['split'],chairs=len(truth),edge=min(x,y,w-X,h-Y)<=2,
                    fraction=round((X-x)*(Y-y)/(w*h),6),result={t:v[i] for t,v in status.items()}))
            if len(truth)<4:continue
            im=im.convert('RGB')
            draw=ImageDraw.Draw(im)
            for i,box in truth.items():
                draw.rectangle(box,outline='lime' if status['configured'][i]=='hit' else 'orange',width=max(2,w//330))
            for n,v,b in f['detections']:
                if n=='chair':draw.rectangle(b,outline='magenta',width=max(1,w//500))
            im.thumbnail((395,270))
            images.append((key,im))
    sheet=Image.new('RGB',(800,300*((len(images)+1)//2)))
    for i,(key,im) in enumerate(images):
        x,y=i%2*400,i//2*300
        sheet.paste(im,(x,y))
        ImageDraw.Draw(sheet).text((x,y+272),key)
    sheet.save(cache/'chair-density.png')
    assert len(rows)==89
    groups={}
    for name,check in [('dense',lambda r:r['chairs']>=4),('other',lambda r:r['chairs']<4)]:
        part=list(filter(check,rows))
        groups[name]=dict(frames=len({r['key'] for r in part}),boxes=len(part),
            counts={t:Counter(r['result'][t] for r in part) for t in models},
            shared=sum('hit' not in r['result'].values() for r in part))
    train=Counter()
    for r in manifest['records']:
        if r['side']=='train' and r['key'].startswith('room/'):
            p=target.parent/r['path']
            lines=pinned(p.parent.parent/'labels'/(p.stem+'.txt'),r['label']).decode().splitlines()
            train[sum(CLASSES['room'][int(line.split()[0])]=='chair' for line in lines)]+=1
    assert sum(train.values())==104 and sum(k*v for k,v in train.items())==181
    key='room/commons-78836084'
    # Four seats between five armrests on the left and three between four on the right.
    boxes=[[20,236,132,334],[69,220,156,296],[101,210,172,272],[126,202,183,254],
           [193,198,245,233],[244,197,295,228],[293,197,348,244],
           [350,202,408,258],[361,211,440,281],[378,221,472,310]]
    truth=[['chair',b] for b in boxes]
    proposed=dict(status='pending independent review',key=key,truth=truth,models={})
    with Image.open(paths[key]) as im:
        assert im.size==(500,375)
        im=im.convert('RGB').resize((1000,750))
        draw=ImageDraw.Draw(im)
        for i,(x,y,X,Y) in enumerate(boxes):
            color=['cyan','yellow','lime','orange'][i%4]
            draw.rectangle((2*x,2*y,2*X,2*Y),outline=color,width=2)
            draw.text((2*x+2,2*y+1),str(i+1),fill=color)
        im.crop((0,350,1000,690)).save(cache/'lounge-candidate.png')
    for t,m in models.items():
        f=m['frames'][key]
        assert len(f['truth'])==12 and f['split']=='supplement'
        proposed['image']=f['image']
        proposed['models'][t]=dict(original=f['counts']['chair'],
            revised=score(CLASSES['room'],truth,f['detections'])['chair'])
    print(train,proposed['models'])
    out.mkdir(exist_ok=True)
    save(out/'objects.json',canonical(dict(groups=groups,rows=rows)))
    save(out/'review.json',canonical(dict(train={str(k):v for k,v in train.items()},proposal=proposed,
        objectsHash=sha((out/'objects.json').read_bytes()))))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
