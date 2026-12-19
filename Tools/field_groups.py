from review_joint_725 import load,receipts,root,template,pinned,verify,require,digest,save,canonical,sha,Path,json,Counter,defaultdict
from audit_review_sources import aliases,audit,norm
import html,re,sys
from materialize_six_candidates import plan,CLASSES
from urllib.parse import unquote
batches={'bronze-field-20261219':('6308b5de58fd84a569c783fc3ac7a5db85c078977e9194f1778cb0f2a786f6b3','fee2c43bda467eaaa0f891b60114a2d3a6d8eb94ced787a735fc68e64199ec03'),
'field-three-20261219':('8e4b669c30ff05e0ac01010f0e328acd6710ee379b3784294c2151b6eb7e0408','23b47cf5c85b0380675822da68f44c89d0b33e55be83f530d02755956035104a')}
def scan():
 data=load()
 seen=set()
 audit(seen)
 credits,_,rows,blind=plan()
 for t in credits:seen.update(aliases([t['author'],t['page'],t['original'],t['image']]))
 for t in rows.values():seen.update(aliases([t['source'],t['image']]))
 for t in json.loads(pinned(Path('Reports/six-blind-queue-20261218/reserve.json'),'c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11'))['records']:
  seen.update(aliases([t['author'],t['page'],t['sha256']]))
 for t in json.loads(pinned(Path('Reports/indoor-fit-20261219/manifest.json'),'b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab'))['groups']:
  seen.update(aliases([t['author'],t['page'],t['image']]))
 return data,seen,blind

from zipfile import ZipFile,ZipInfo
from io import BytesIO
out=Path('Reports/field-groups-20261219')
def identities(artist):
 a=html.unescape(unquote(artist))
 users=re.findall(r'/wiki/User:([^"?#/]+)',a,re.I)
 flickr=re.findall(r'flickr\.com/(?:people|photos)/([^"/?#]+)',a,re.I)
 pano=re.findall(r'panoramio\.com/user/(\d+)',a,re.I)
 return aliases(['user:'+u for u in users]+['flickr:'+u for u in flickr])|{'panoramio:'+x for x in pano}
def history(seen):
 pages=set()
 for x in ['Reports/six-active-20261218/index.json','Reports/six-test-lock-20261218/test.json','Reports/six-blind-queue-20261218/reserve.json']:
  for r in json.loads(Path(x).read_bytes())['records']:
   seen.update(aliases([r.get('page'),r.get('source_page'),r.get('author')]+r.get('aliases',[])))
   seen.add('id:'+r.get('id',r.get('key','')).split('/')[-1])
 for r in plan()[2].values():seen.add('id:'+r['key'].split('/')[-1])
 hashes={}
 files=sorted(set(root.glob('*/meta-*.json'))|set(root.glob('*/more.json')))
 for p in files:
  if p.stat().st_size>2000000:continue
  raw=p.read_bytes()
  m=json.loads(raw)
  if not isinstance(m,dict):continue
  records=m.get('query',{}).get('pages',[])
  if not isinstance(records,list) or not records:continue
  hashes[p.as_posix()]=sha(raw)
  for row in records:
   if not row.get('imageinfo'):continue
   info=row['imageinfo'][0]
   if 'id:commons-'+str(row['pageid']) in seen or aliases([info.get('descriptionurl')])&seen:
    pages.add(row['pageid'])
    seen.update(identities(info.get('extmetadata',{}).get('Artist',{}).get('value','')))
 return hashes,len(pages)
def evaluate(files):
 data,seen,blind=scan()
 hashes,n=history(seen)
 groups={}
 counts=Counter()
 labels={}
 used=set()
 for batch,(pin,h) in batches.items():
  sub=Path('Reports')/batch
  page=root/batch/'review.html'
  pinned(page,h)
  d=template(page)[1]
  require(pin==d['pin'] and not d['membership'],batch)
  data[pin]=d
  rows={r['key']:r for r in d['rows']}
  doc=json.loads(pinned(sub/'binding.json',pin))
  require(doc['split'] is None and not doc['training_approved'],batch)
  for r in doc['records']:
   s=r['source']
   if 'hold' in r:continue
   profile=s.get('profile','statue')
   i=s['id']
   group='commons-'+str(i)
   key=profile+'/'+group
   row=rows.pop(key)
   meta=Path(s['meta']) if 'profile' in s else root/'statue-beast-20261217'/s['meta']
   e,=[e for e in json.loads(pinned(meta,s['metadataHash']))['query']['pages'] if e['pageid']==i]
   info=e['imageinfo'][0]
   artist=info['extmetadata']['Artist']['value']
   require(info['descriptionurl']==s['page'] and info['extmetadata']['LicenseUrl']['value']==s['license']
           and html.unescape(re.sub('<[^>]+>','',artist)).strip()==s['author']==row['source'],key)
   tags=identities(artist)|aliases([s['author'],s['page'],r['sha256']])|{'id:'+group}
   require(not tags&(seen|used),(key,tags&(seen|used)))
   used.update(tags)
   image=root/batch/f'{i}.jpg'
   require(row['image']==r['sha256']==digest(image) and row['image'] not in blind and row['url']==image.resolve().as_uri(),key)
   label=sub/'labels'
   if profile!='statue':label/=profile
   raw=pinned(label/(group+'.txt'),r['label'])
   require(row['label']==sha(raw) and doc['classes']==(CLASSES['statue'] if profile=='statue' else {p:CLASSES[p] for p in ['bugs','tree','room']}),key)
   verify(raw,row)
   require(r['distance']>7 and row['size']==r['size'],key)
   counts.update(t[0] for t in row['gt'])
   labels[profile+'/labels/'+group+'.txt']=raw
   groups[key]=dict(group=group,identities=sorted(identities(artist)),author=s['author'],page=s['page'],license=s['license'],
        image=row['image'],label=row['label'],batch=batch,boxes=len(row['gt']),split='reserved_pending_review')
  require(not rows,batch)
 require(len(groups)==12 and sum(counts.values())==17,'coverage')
 records=[r for d in data.values() for r in d['rows']]
 require(len(set(r['key'] for r in records))==len(records)==737 and len(set(r['image'] for r in records))==733,'combined')
 report,dec=receipts(data,files)
 room=next(r for r in records if r['key']=='room/commons-104812612')
 a,b=room['gt'][0],room['gt'][-1]
 require(a==['chair',[4,333,95,433]] and b==['dining table',[0,351,96,434]],'overlap revision')
 buf=BytesIO()
 with ZipFile(buf,'w') as z:
  for path,raw in sorted(labels.items()):z.writestr(ZipInfo(path),raw)
  z.writestr(ZipInfo('sources.json'),canonical(dict(groups=groups,classes={p:CLASSES[p] for p in ['statue','bugs','room','tree']})))
 with ZipFile(buf) as z:
  require(z.testzip() is None and all(z.read(k)==v for k,v in labels.items()),'archive')
 save(out/'pending-labels.zip',buf.getvalue())
 return dict(counts=counts,groups=groups,metadata=hashes,historyPages=n,labels=sha(buf.getvalue()),receipts=report,
    reviewMissing=sum(not dec.get(r['key']) for r in records),overlap=dict(image=room['image'],label=room['label'],iou=91*82/(91*100+96*83-91*82),action='keep distinct classes'),
    independent_review_verified=False,training_approved=False)
if __name__=='__main__':
 doc=evaluate(list(map(Path,sys.argv[1:])))
 raw=canonical(doc)
 save(root/('field-status-'+sha(raw)[:16]+'.json') if sys.argv[1:] else out/'audit.json',raw)
 print(sha(raw),doc['counts'],doc['reviewMissing'],doc['historyPages'],len(doc['metadata']),doc['overlap']['iou'])

