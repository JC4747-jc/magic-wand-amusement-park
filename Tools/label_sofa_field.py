"""Check held photos against the existing development pool. No training or inference."""
from sofa_field import *
from field_groups import scan,history,identities,batches
def tags(s):
 m=Path(s['meta']) if 'profile' in s else root/'statue-beast-20261217'/s['meta']
 e,=[v for v in json.loads(pinned(m,s['metadataHash']))['query']['pages'] if v['pageid']==s['id']]
 return identities(e['imageinfo'][0]['extmetadata']['Artist']['value'])|aliases([s['author'],s['page']])|{'id:commons-'+str(s['id'])}
from collections import Counter
boxes={
 5403827:[[14,151,482,375]],
 135604686:[[10,14,492,227]],
 203720771:[[0,9,406,375]],
 107350052:[[154,192,366,306]],
 32817739:[[15,178,241,290],[232,172,486,284]],
 98220842:[[103,6,404,281]],
}
holds={
 37320206:'person obscures couch and adjacent seat edge',
 69236740:'ambiguous partial furniture at right',
 9571874:'both arms and base cut, almost full image',
 164955239:'sectional and ambiguous seating in shadows',
 198569885:'unclear separation of rear benches and dining tables',
 67001339:'partial seat at right, ambiguous red furniture behind',
 91650101:'both arms cut and underexposed base',
}
def build():
 _,seen,blind=scan()
 history(seen)
 for batch,(pin,_) in batches.items():
  for r in json.loads(pinned(Path('Reports')/batch/'binding.json',pin))['records']:
   seen.update(tags(r['source']))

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
 for r in json.loads(pinned(Path('Reports/field-three-20261219/binding.json'),batches['field-three-20261219'][0]))['records']:
  known[r['sha256']]=signature(pinned(root/'field-three-20261219'/(str(r['source']['id'])+'.jpg'),r['sha256']))
 require(len(known)==787,'development count')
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
   n='couch'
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
          classes={k:CLASSES[k] for k in ['room']},training_approved=False,independent_review_verified=False,split=None)
 save(out/'binding.json',canonical(doc))
 print(sum(t['bytes'] for t in items),counts,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()



