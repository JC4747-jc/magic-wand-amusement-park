"""Separate, label-free review page for 12 unassigned photos. No automatic approvals."""
from field_groups import root,out,Path,CLASSES,json,digest,pinned,save,canonical,sha,require,sys
from check_blind_return import check,unique
from base64 import b64encode
from PIL import Image
from io import BytesIO

folder=root/out.name
def build(sofa=False):
 if sofa:
  report=Path('Reports/sofa-field-20261219')
  records=json.loads(pinned(report/'binding.json','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'))['records']
  groups={}
  for r in records:
   if 'hold' in r:continue
   group='commons-'+str(r['source']['id'])
   groups['room/'+group]=dict(group=group,image=r['sha256'],batch=report.name)
  doc=dict(groups=groups)
 else:
  report=out
  doc=json.loads(pinned(out/'audit.json','28b78b28ca3e2e3ac12cf4a07b5a452fc6e79bb972f488bf110c2d71ea115640'))
 rows=[]
 mapping=[]
 for k,g in sorted(doc['groups'].items(),key=lambda t:t[1]['image']):
  raw=pinned(root/g['batch']/(g['group'].removeprefix('commons-')+'.jpg'),g['image'])
  with Image.open(BytesIO(raw)) as im:
   require(im.format=='JPEG' and im.getexif().get(274,1)==1,k)
   size=list(im.size)
  mapping.append(dict(key=k,hash=g['image'],size=size))
  rows.append(dict(profile=k.split('/')[0],hash=g['image'],size=size,src=b64encode(raw).decode('ascii')))
 names={r['profile']:CLASSES[r['profile']] for r in rows}
 require(len({r['hash'] for r in rows})==len(rows)==(6 if sofa else 12),'photos')
 version=sha(canonical([mapping,names]))
 template=pinned(Path('Tools/blind_review.html'),'8c10b0652d39860cdd92101d041f48a1e16e5175ef09558add67699b936608bc').decode()
 payload=json.dumps(dict(rows=rows,names=names,version=version))
 filename='room-extra-blind-review.json' if sofa else 'field-blind-review.json'
 page=template.replace('/*QUEUE*/null',payload).replace('blind-review.json',filename).encode()
 require(page.count(payload.encode())==1 and all(k.encode() not in page for k in doc['groups']),'hint')
 save(root/report.name/'review.html',page)
 q=dict(mapping=mapping,version=version,names=names,html=sha(page),approved=False)
 save(report/'queue.json',canonical(q))
 return q
def validate(raw,q):
 require(len(raw)<=2000000,'size')
 doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
 require(set(doc)=={'version','reviewer','answers'} and isinstance(doc['answers'],dict),'schema')
 for a in doc['answers'].values():
  require(set(a)=={'status','boxes'},'fields')
 return check(doc,q,q['names'])
if __name__=='__main__':
 args=sys.argv[1:]
 sofa=args[:1]==['--room-extra']
 q=build(sofa)
 print(q['html'],q['version'])
 for arg in args[1:] if sofa else args:
  path=Path(arg)
  require(path.stat().st_size<=2000000,'size')
  print(validate(path.read_bytes(),q))

