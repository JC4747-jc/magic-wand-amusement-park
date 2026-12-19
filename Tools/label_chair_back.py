"""Check held photos against the existing development pool. No training or inference."""
from sofa_field import *
from chair_back import collect,dest
from label_sofa_field import tags,scan,history,batches,Counter
out=Path('Reports')/dest.name
from audit_picf_groups import development_725, fingerprint, match
boxes={
 102126742:[[0,288,500,506],[32,255,153,312],[290,248,384,312],[435,269,500,339]],
 113884609:[[16,98,445,419],[102,220,325,419],[210,106,245,131],[240,48,295,114],[330,94,389,112],[425,118,456,186],[405,164,463,419]],
}
holds={
 166984758:'occupied chairs behind diners and clipped at bottom',
 76116184:'uncertain upholstered seating through doorway, cropped right foreground',
 24677048:'overlapping occupied chairs and ambiguous covered furniture at right',
 81965363:'crowded banquet and seated people obscure chairs',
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
 prior_batch='dining-perspective-20261219'
 for t in json.loads(pinned(Path('Reports')/prior_batch/'binding.json','3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9'))['records']:
  seen.update(tags(t['source']))
  known[t['sha256']]=signature(pinned(root/prior_batch/(str(t['source']['id'])+'.jpg'),t['sha256']))
 inputs={}
 dev=list(development_725(Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets'),inputs,{}))
 require(len(dev)==725,'dev')
 pairs=Counter()
 for page,h in [(PAGE,json.loads(pinned(Path('Reports/review-distance-20261219/groups.json'),'766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f'))['page']),
                (root/'indoor-revised-review.html','60efa9990d3e59be0e07ba0cbd9f4a3f049b86220aa477ffc5ee3979fee16f37')]:
  pinned(page,h)
  for r in template(page)[1]['rows']:
   require(r['image'] not in blind,'blind overlap')
   if r['image'] not in known:
    known[r['image']]=signature(pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image']))
 require(len(known)==776,'development count')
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
  fp=fingerprint(raw,str(i),str(i),'candidate')
  for old in dev:
   require(not match(fp,old),(i,old['key']))
   pairs[old['split']]+=1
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
   draw.rectangle((x,y,X-1,Y-1),outline=['#ff30bc','#00ffff','#ffff00','#10ff40','#4080ff','#ff7040','#aa50ff'][j],width=2)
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
 doc=dict(dev_pairs=pairs,inputs=inputs,records=items,review=sha(buf.getvalue()),priorImages=len(known),counts=counts,
          classes={k:CLASSES[k] for k in ['room']},training_approved=False,independent_review_verified=False,split=None,proposed_use="development-training-only",blindHashes=len(blind))
 save(out/'binding.json',canonical(doc))
 print(sum(t['bytes'] for t in items),counts,sha(canonical(doc)),doc['review'])
if __name__=='__main__':build()
