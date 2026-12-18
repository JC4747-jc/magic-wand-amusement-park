from pathlib import Path
import json,zipfile,collections,cv2,numpy as np
root=Path('Find lighter')
out=root/'audit_khnh'
rows=json.loads((out/'audit.json').read_text())
z=zipfile.ZipFile(root/'Khnh_v8_source.zip')
review=out/'review'
review.mkdir(exist_ok=True)
counts=collections.Counter()
kept=[]
for i,r in enumerate(rows):
    reason=next(iter(r['issues']),None)
    if not reason:
        reason='previous_similarity' if r['near_old'] else 'sequence_similarity' if any((r['dh']^v).bit_count()<=4 for v in kept) else 'review'
    counts[reason]+=1
    r['stage']=reason
    if reason!='review': continue
    kept.append(r['dh'])
    j=(len(kept)-1)%25
    if not j: sheet=np.zeros((850,1250,3),np.uint8)
    im=cv2.imdecode(np.frombuffer(z.read(r['name']),np.uint8),1)
    w,h=r['size']
    scale=min(248/w,148/h)
    im=cv2.resize(im,(round(w*scale),round(h*scale)))
    h,w=im.shape[:2]
    for x,y,b,d in r['boxes']:
        cv2.rectangle(im,(int((x-b/2)*w),int((y-d/2)*h)),(int((x+b/2)*w),int((y+d/2)*h)),(0,0,255),2)
    y,x=j//5*170,j%5*250
    sheet[y:y+h,x:x+w]=im
    cv2.putText(sheet,str(i),(x+5,y+165),0,.5,(255,255,255))
    if j==24: cv2.imwrite(str(review/f'{len(kept)//25:03}.jpg'),sheet)
if len(kept)%25: cv2.imwrite(str(review/f'{len(kept)//25+1:03}.jpg'),sheet)
(out/'staging.json').write_text(json.dumps(dict(counts=counts,images=rows),indent=1))
print(counts)
