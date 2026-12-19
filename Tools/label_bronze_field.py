"""Create local overlays and export only candidate boxes, never negative labels for holds."""
from bronze_field import *
from materialize_six_candidates import template,PAGE,verify
from PIL import ImageDraw
boxes={7864170:[[111,125,211,244],[217,111,387,358]],103819491:[[76,80,414,487]],
       165932792:[[205,43,348,243]],7763740:[[35,75,448,299]]}
held={37913767:'dog outline joins surrounding sculpture',183546884:'background stone figures need scope review',
      151002406:'truncated Madrid lion, location overlap unresolved'}
def build():
 guard()
 items=collect()
 require(len(items)==7 and set(ids)==boxes.keys()|held.keys(),'scope')
 pages=[PAGE,root/'indoor-revised-review.html']
 pinned(pages[1],'60efa9990d3e59be0e07ba0cbd9f4a3f049b86220aa477ffc5ee3979fee16f37')
 known={}
 for page in pages:
  for r in template(page)[1]['rows']:
   if r['image'] in known:continue
   b=pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image'])
   known[r['image']]=signature(b)
 require(len(known)==762,len(known))
 prior=set().union(*known.values())
 used=set()
 sheet=Image.new('RGB',(1000,891))
 for j,r in enumerate(items):
  s=r['source']
  i=s['id']
  raw=pinned(dest/f'{i}.jpg',r['sha256'])
  sig=signature(raw)
  r['distance']=min((x^y).bit_count() for x in sig for y in prior)
  prior.update(sig)
  tags=aliases([s['author'],s['page'],r['sha256']])
  require(not tags&used and r['distance']>7,i)
  used.update(tags)
  if i in held:
   r['hold']=held[i]
   continue
  im=Image.open(BytesIO(raw)).convert('RGB')
  w,h=im.size
  draw=ImageDraw.Draw(im)
  lines=[]
  for x,y,X,Y in boxes[i]:
   lines.append('1 '+' '.join(format(q,'.17g') for q in ((x+X)/(2*w),(y+Y)/(2*h),(X-x)/w,(Y-y)/h)))
   draw.rectangle((x,y,X-1,Y-1),outline='#ff30bc',width=2)
  label=('\n'.join(lines)+'\n').encode()
  verify(label,dict(profile='statue',gt=[['BronzeBeast',b] for b in boxes[i]],size=r['size']))
  r.update(boxes=boxes[i],label=sha(label),status='pending-review')
  save(out/'labels'/f'commons-{i}.txt',label)
  sheet.paste(im,((j%2)*500,0 if j<2 else 516))
  print(i,r['distance'],r['label'][:12])
 buf=BytesIO()
 sheet.save(buf,format='JPEG',quality=95)
 save(dest/'review.jpg',buf.getvalue())
 doc=dict(records=items,review=sha(buf.getvalue()),sources=[digest(p) for p in pages],priorImages=len(known),
          classes=['Statue','BronzeBeast'],training_approved=False,independent_review_verified=False,split=None)
 save(out/'binding.json',canonical(doc))
 print(sum(t['bytes'] for t in items),[t['distance'] for t in items])
if __name__=='__main__':build()
