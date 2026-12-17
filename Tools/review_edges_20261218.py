"""Render numbered contact sheets for edge-touching boxes from the pinned seven-profile dataset."""
import hashlib, io, json, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw
root = Path('.codex-tmp/yolo-training')
src = root/'seven-statue-far-20261218.zip'
out = Path('Reports/edge-review-20261218')
out.mkdir(exist_ok=True)
with src.open('rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!='daf859588f4fdc0ad4663e8e407a442da07d600e9a5262163ad1e14c450402f1':
        raise ValueError(src)
manifest = []
with zipfile.ZipFile(src) as z:
    names = {p.split('/')[0]:json.loads(z.read(p).split(b'names: ')[1])
             for p in z.namelist() if p.endswith('/data.yaml')}
    total = 0
    for r in json.loads(z.read('index.json'))['records']:
        hits = []
        lines = z.read(r['label']).splitlines()
        if len(lines) != len(r['classes']):
            raise ValueError(r['id'])
        for i,l in enumerate(lines):
            c,x,y,w,h = map(float,l.split())
            if not c.is_integer() or c<0 or names[r['profile']][int(c)]!=r['classes'][i]:
                raise ValueError((r['id'],i,c,r['classes']))
            total += 1
            box = [x-w/2,y-h/2,x+w/2,y+h/2]
            edges = ''.join(k for k,v in zip('LTRB',[box[0],box[1],1-box[2],1-box[3]]) if v<=1e-6)
            if edges:
                hits.append(dict(line=i+1,cls=r['classes'][i],edges=edges,xyxy=box))
        if not hits:
            continue
        j = len(manifest)
        if j%25==0:
            page = Image.new('RGB',(1100,950),'#131822')
            dr = ImageDraw.Draw(page)
        img = Image.open(io.BytesIO(z.read(r['image']))).convert('RGB')
        img.thumbnail((216,166))
        x,y = j%5*220+2, j%25//5*190+2
        page.paste(img,(x,y))
        for hit in hits:
            dr.rectangle([pos+round(t*(s-1)) for pos,t,s in zip([x,y]*2,hit['xyxy'],img.size*2)],outline='#20ffff')
        dr.text((x,y+167),str(j+1)+' '+','.join(h['cls'] for h in hits)[:30])
        manifest.append(dict(number=j+1,id=r['id'],profile=r['profile'],split=r['split'],hits=hits))
        if j%25==24:
            page.save(out/f'page-{j//25+1}.jpg',quality=91)
    if len(manifest)%25:
        page.save(out/f'page-{j//25+1}.jpg',quality=91)
(out/'boxes.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(total,len(manifest),Counter(h['cls'] for r in manifest for h in r['hits']))

