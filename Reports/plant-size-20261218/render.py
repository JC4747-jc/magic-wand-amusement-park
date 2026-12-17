from pathlib import Path
from PIL import Image,ImageDraw
from zipfile import ZipFile
import hashlib,io,json
def check(data,pin):
    if hashlib.sha256(data).hexdigest()!=pin:raise ValueError('Input changed')
    return data
d=json.loads(Path(__file__).with_name('comparison.json').read_bytes())
prior=json.loads(check(Path('Reports/interior-fit-20261218/comparison.json').read_bytes(),d['source']))
neg=json.loads(check(Path('TrainingData/negatives-20261218.json').read_bytes(),d['queue']))
plate=next(Path(r['path']) for r in neg['records'] if r['id']=='17659012')
page=Image.new('RGB',(1320,1188),'#121c28')
with ZipFile('.codex-tmp/yolo-training/six-dev-652-20261218.zip') as z:
    for j,key in enumerate(['commons-116617715','commons-30320997','commons-58925193','commons-11018859','f6c96385814bff1b','17659012']):
        k='plant/'+key if j<5 else key
        raw=z.read('plant/valid/images/'+key+'.jpg') if j<5 else plate.read_bytes()
        for i,m in enumerate(['baseline','confusers','interior']):
            ref=prior['profiles']['plant'][m]['frames'][k]
            check(raw,ref['image'])
            for a,size in enumerate(['640','960']):
                r=d['profiles']['plant'][m]['frames'][k][size]
                image=Image.open(io.BytesIO(raw)).convert('RGB')
                w,h=image.size
                image.thumbnail((218,173))
                draw=ImageDraw.Draw(image)
                for entries,color in [(ref['gt'],'cyan'),(r['detections'],'#ff3388')]:
                    for entry in entries:
                        l,t,u,b=entry[-1]
                        draw.rectangle((l*image.width/w,t*image.height/h,u*image.width/w,b*image.height/h),outline=color,width=1)
                x=(i*2+a)*220;y=j*198
                page.paste(image,(x,y+20))
                ImageDraw.Draw(page).text((x+2,y+2),f"{m} {size}   {key.split('-')[-1][:9]}",fill='white')
page.save('.codex-tmp/plant-resolution.png')
