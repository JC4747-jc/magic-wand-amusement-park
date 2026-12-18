"""Local candidate duplicate screening. Never access frozen test photos."""
from review_plant_edges import PAGE,template,save,canonical,digest,require,url2pathname,urlsplit,Path
import cv2,numpy as np,re,unicodedata
from PIL import Image,ImageDraw
cv2.setNumThreads(1)
pin=digest(PAGE)
require(pin=='1cd09bd532988db7936ade114e0d29d8e2b9b92a398459f7884fd0f8aad8b7d8','page')
rows=template(PAGE)[1]['rows']
require(len(rows)==685 and all(r.get('change')=='plants' for r in rows[676:]),'order')
def name(v):
    v=re.split(r' from | at | · ',v.casefold())[0].split(':')[-1]
    return ''.join(t for t in unicodedata.normalize('NFKD',v) if t.isalnum())
def path(r):return Path(url2pathname(urlsplit(r['url']).path))
def hashes(im):
    a=cv2.resize(im,(32,32),interpolation=cv2.INTER_AREA)
    d=cv2.dct(a.astype(np.float32))[:8,:8].flatten()[1:]
    return d>np.median(d)
orb=cv2.ORB_create(nfeatures=500)
bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
for row in rows:
    p=path(row)
    require(digest(p)==row['image'],p)
    im=cv2.imdecode(np.fromfile(p,dtype=np.uint8),0)
    row['hashes']=[hashes(im),hashes(cv2.flip(im,1))]
    row['features']=orb.detectAndCompute(im,None)[1] if row['profile']=='plant' else None
    row['authors']={name(v) for v in row['source'].split('|') if name(v)}
out=dict(page=pin,rows=[],pairs=0,orb_pairs=0)
sheet=Image.new('RGB',(960,9*105),'#101722')
draw=ImageDraw.Draw(sheet)
for i in range(676,685):
    x=rows[i]
    pairs=[]
    for j,y in enumerate(rows[:i]):
        dist=min(int(np.sum(x['hashes'][0]!=v)) for v in y['hashes'])
        a,b=x['features'],y['features']
        matches=None
        if a is not None and b is not None:
            matches=sum(m.distance<40 for m in bf.match(a,b))
            out['orb_pairs']+=1
        pairs.append(dict(index=j,distance=dist,matches=matches,shared=sorted(x['authors']&y['authors'])))
    out['pairs']+=len(pairs)
    close=sorted(pairs,key=lambda z:z['distance'])[:2]
    similar=sorted((z for z in pairs if z['matches']!=None),key=lambda z:-z['matches'])[:2]
    shared=[z for z in pairs if z['shared']]
    out['rows'].append(dict(index=i,key=x['key'],nearest=close,orb=similar,shared=shared))
    for col,k in enumerate([i]+[z['index'] for z in close+similar]):
        im=Image.open(path(rows[k])).convert('RGB')
        im.thumbnail((189,86))
        u,v=col*192,(i-676)*105
        sheet.paste(im,(u,v))
        draw.text((u,v+86),str(k)+' '+rows[k]['key'][:22],'white')
    print(i,close[0]['distance'],similar[0]['matches'],len(shared))
target=PAGE.parent/'plant-neighbors.png'
sheet.save(target)
out['sheet']=digest(target)
print(out['pairs'],out['orb_pairs'],out['sheet'])
save(Path('Reports/plant-neighbors-20261218/screen.json'),canonical(out))
