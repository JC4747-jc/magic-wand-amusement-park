"""Check held photos against the existing development pool. No training or inference."""
from sofa_field import *
from dining_perspective import collect,dest
from label_sofa_field import tags,scan,history,batches,Counter
out=Path('Reports')/dest.name
boxes={
 20639628:[[55,22,419,310],[25,52,226,316],[92,12,239,236],[256,7,398,230],[274,39,465,309]],
 76004379:[[69,106,392,355],[96,201,281,375],[320,139,486,354],[94,102,160,150],[293,54,352,118],[139,39,201,124]],
 26837806:[[19,94,488,333],[0,189,107,333],[0,54,89,190],[40,0,151,105],[171,0,289,106],[301,32,417,144]],
 113156275:[[113,388,431,640],[89,421,245,667],[263,405,415,623],[209,373,257,417],[358,364,419,421]],
}
holds={
 84774242:'potential additional chair hidden by flower arrangement',
 169197812:'ambiguous chair fragments beside sofa and lower left edge',
 5091993:'right chair count unresolved in dark area',
 153663587:'crowded seating and diners occlude rear row',
 23092509:'dense rows of tiny partial chairs',
 28761925:'overlapping spindles prevent reliable seat separation',
 31311899:'multiple cropped tables and chairs',
 150591645:'partial upholstered seat at right, class ambiguous',
 114208390:'no clear table edges in close-up',
 27242724:'back row obscured by people and coats',
}
def build():
 _,seen,blind=scan()
 history(seen)
 for batch,(pin,_) in batches.items():
  for r in json.loads(pinned(Path('Reports')/batch/'binding.json',pin))['records']:
   seen.update(tags(r['source']))

 for r in json.loads(pinned(Path('Reports/sofa-field-20261219/binding.json'),'9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'))['records']:
  seen.update(tags(r['source']))
 for folder,pin in [('six-blind-queue-20261218','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'),
                    ('field-groups-20261219','ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda'),
                    ('sofa-field-20261219','263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad')]:
  blind.update(t['hash'] for t in json.loads(pinned(Path('Reports')/folder/'queue.json',pin))['mapping'])
 require(len(blind)==110,'quarantine')
 items=collect()
 require({r['source']['id'] for r in items}==boxes.keys()|holds.keys(),'coverage')
 known={}
 for page,h in [(PAGE,json.loads(pinned(Path('Reports/review-distance-20261219/groups.json'),'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f'))['page']),
                (root/'indoor-revised-review.html','60efa9990d3e59be0e07ba0cbd9f4a3f049b86220aa477ffc5ee3979fee16f37')]:
  pinned(page,h)
  for r in template(page)[1]['rows']:
   if r['image'] not in known:
    known[r['image']]=signature(pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image']))
 require(len(known)==762,'development count')
 prior=set().union(*known.values())
 sheet=Image.new('RGB',(1000,2100))
 counts=Counter()
 offsets=[0,0]
 for r in items:
  i=r['source']['id']
  p=r['source']['profile']
  raw=pinned(dest/f'{i}.jpg',r['sha256'])
  t=tags(r['source'])
  require(not t&seen and r['sha256'] not in blind,i)
  seen.update(t)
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
   n='chair' if j else 'dining table'
   gt.append([n,b])
   counts[n]+=1
   lines.append(str(CLASSES[p].index(n))+' '+' '.join(format(q,'.17g') for q in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
   draw.rectangle((x,y,X-1,Y-1),outline=['#ff30bc','#00ffff','#ffff00','#10ff40','#4080ff','#ff7040'][j],width=2)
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
          classes={k:CLASSES[k] for k in ['room']},training_approved=False,independent_review_verified=False,split=None,proposed_use="development-training-only",blindHashes=len(blind))
 save(out/'binding.json',canonical(doc))
 print(sum(t['bytes'] for t in items),counts,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()





