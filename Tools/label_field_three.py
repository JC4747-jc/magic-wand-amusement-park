"""Check held photos against the existing development pool. No training or inference."""
from field_three import *
from collections import Counter
boxes={
26688897:[[39,7,455,331]],
116117323:[[97,28,486,739]],
42107212:[[36,16,364,324]],
8344138:[[84,59,282,269]],
53699276:[[56,165,145,257]],
55141116:[[110,24,352,283]],
15923286:[[109,209,401,321],[48,195,82,245]],
168319738:[[230,191,355,305],[196,173,252,277],[229,205,313,332],[329,173,398,286]],
}
holds={
38856933:'crowded meal, occlusion',
6855009:'ambiguous partial green seat at right edge and far backs',
146826193:'bench and stool class unresolved',
200164631:'isolated limb, no body',
139558333:'multiple leg tips cut, near full frame',
45084951:'both sides of crown cut',
168319739:'person and obscured seating',
12685850:'only fragment of possible furniture at edge',
143121532:'dense chairs behind barrier, partial backs',
58544928:'people and floor seating outside current scope',
}

def build():
 items=collect()
 require({r['source']['id'] for r in items}==boxes.keys()|holds.keys(),'coverage')
 known={}
 for page,h in [(PAGE,json.loads(pinned(Path('Reports/review-distance-20261219/groups.json'),'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f'))['page']),
                (root/'indoor-revised-review.html','60efa9990d3e59be0e07ba0cbd9f4a3f049b86220aa477ffc5ee3979fee16f37')]:
  pinned(page,h)
  for r in template(page)[1]['rows']:
   if r['image'] not in known:
    known[r['image']]=signature(pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image']))
 for r in json.loads((Path('Reports/bronze-field-20261219/binding.json')).read_bytes())['records']:
  known[r['sha256']]=signature(pinned(root/'bronze-field-20261219'/(str(r['source']['id'])+'.jpg'),r['sha256']))
 require(len(known)==769,'development count')
 prior=set().union(*known.values())
 sheet=Image.new('RGB',(1000,2100))
 counts=Counter()
 offsets=[0,0]
 for r in items:
  i=r['source']['id']
  p=r['source']['profile']
  raw=pinned(dest/f'{i}.jpg',r['sha256'])
  sig=signature(raw)
  r['distance']=min((x^y).bit_count() for x in sig for y in prior)
  prior.update(sig)
  print(i,r['distance'])
  if i in holds:
   r['hold']=holds[i]
   continue
  require(r['distance']>7,i)
  im=Image.open(BytesIO(raw)).convert('RGB')
  w,h=im.size
  draw=ImageDraw.Draw(im)
  lines=[]
  gt=[]
  for j,b in enumerate(boxes[i]):
   x,y,X,Y=b
   n={'bugs':'Spider','tree':'Tree','room':'chair' if j else 'dining table'}[p]
   gt.append([n,b])
   counts[n]+=1
   lines.append(str(CLASSES[p].index(n))+' '+' '.join(format(q,'.17g') for q in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
   draw.rectangle((x,y,X-1,Y-1),outline='#00ffff' if j else '#ff30bc',width=2)
  label=('\n'.join(lines)+'\n').encode()
  verify(label,dict(profile=p,gt=gt,size=r['size']))
  r.update(gt=gt,label=sha(label),status='pending-review')
  save(out/'labels'/p/f'commons-{i}.txt',label)
  col=offsets.index(min(offsets))
  sheet.paste(im,(col*500,offsets[col]))
  offsets[col]+=h
 sheet=sheet.crop((0,0,1000,max(offsets)))
 require(max(offsets)<=2100,offsets)
 buf=BytesIO()
 sheet.save(buf,format='JPEG',quality=95)
 save(dest/'review.jpg',buf.getvalue())
 doc=dict(records=items,review=sha(buf.getvalue()),priorImages=len(known),counts=counts,
          classes={k:CLASSES[k] for k in ['bugs','tree','room']},training_approved=False,independent_review_verified=False,split=None)
 save(out/'binding.json',canonical(doc))
 print(sum(t['bytes'] for t in items),counts,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()

