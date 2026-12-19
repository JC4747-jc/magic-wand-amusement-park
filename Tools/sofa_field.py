from bronze_field import candidates,download,root,guard,Path,json,html,re,sha,pinned,require,save,canonical,digest,Image,BytesIO,aliases,requests,sys,time,signature,url2pathname,urlsplit
from materialize_six_candidates import template,PAGE,verify,CLASSES
from PIL import ImageDraw
dest=root/'sofa-field-20261219'
out=Path('Reports')/dest.name
def sources(dining=False,*,additional=()):
 _,seen,skip=next(candidates())
 for t in json.loads(pinned(Path('Reports/bronze-field-20261219/binding.json'),'6308b5de58fd84a569c783fc3ac7a5db85c078977e9194f1778cb0f2a786f6b3'))['records']:
  seen.update(aliases([t['source']['author'],t['source']['page'],t['sha256']]))
 for t in json.loads(pinned(Path('Reports/field-three-20261219/binding.json'),'8e4b669c30ff05e0ac01010f0e328acd6710ee379b3784294c2151b6eb7e0408'))['records']:
  seen.update(aliases([t['source']['author'],t['source']['page'],t['sha256']]))
 if dining:
  for t in json.loads(pinned(Path('Reports/sofa-field-20261219/binding.json'),'9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b'))['records']:
   seen.update(aliases([t['source']['author'],t['source']['page'],t['sha256']]))
 found={}
 cached={p.name for p in root.glob('*/wiki-*.jpg')}
 categories=['dining'] if dining else ['couches','living rooms','sofa beds']
 categories.extend(additional)
 for name in (['room-dine-20261218'] if dining else [])+['room-home-20261218','room-eval-20261218','room-test-20261217','room-more-20261217']:
  folder=root/name
  cats=json.loads((folder/'categories.json').read_bytes())
  for p in sorted(folder.glob('meta-*.json')):
   for e in json.loads(p.read_bytes())['query']['pages']:
    i=e['pageid']
    cat=cats.get(str(i),'')
    if not any(w in cat.lower() for w in categories):continue
    if 'imageinfo' not in e or 'wiki-'+str(i)+'.jpg' in cached:continue
    t=e['imageinfo'][0]
    ext=t['extmetadata']
    l=ext.get('LicenseUrl',{}).get('value','')
    if not re.fullmatch(r'https://creativecommons.org/(licenses/by(-sa)?/[234]\.0|publicdomain/zero/1\.0)/?',l):continue
    a=html.unescape(re.sub('<[^>]+>','',ext.get('Artist',{}).get('value',''))).strip()
    page=t['descriptionurl']
    if not a or (aliases([a,page])|{'id:commons-'+str(i)})&seen:continue
    u=t.get('thumburl','').split('?')[0]
    if not u.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')) or not u.lower().endswith(('.jpg','.jpeg')):continue
    cf=folder/(cat+'.json')
    if not cf.exists():
     if cat.lower() not in additional:continue
     cf=folder/'categories.json'
     require(json.loads(cf.read_bytes())[str(i)]==cat and t['descriptionurl'].startswith('https://commons.wikimedia.org/wiki/File:'),i)
    else:
     require(any(m['pageid']==i and m['title']==e['title'] for m in json.loads(cf.read_bytes())['query']['categorymembers']),i)
    found[i]=dict(id=i,profile=name.split('-')[0],category=cat,categoryHash=digest(cf),meta=p.as_posix(),metadataHash=digest(p),title=e['title'],author=a,page=page,license=l,url=u)
 return found,seen,skip

ids=[5403827,37320206,69236740,135604686,9571874,164955239,198569885,
     203720771,67001339,107350052,32817739,91650101,98220842]
def collect(fetch=False):
 return collect_batch(dest,ids,sources(),fetch)

def collect_batch(dest,ids,pool,fetch=False):
 found,seen,skip=pool
 used=set()
 records=[]
 for i in ids:
  guard()
  s=found[i]
  tags=aliases([s['author'],s['page']])
  require(not tags&used,i)
  used.update(tags)
  p=dest/f'{i}.jpg'
  receipt=dest/f'{i}.json'
  if not receipt.exists():
   require(not p.exists(),i)
   if not fetch:continue
   time.sleep(3)
   try: raw=download(s['url'],800000)
   except (requests.RequestException,ValueError) as e:
    print(i,str(e)[:100])
    if getattr(getattr(e,'response',None),'status_code',None)==429:break
    continue
   require(sha(raw) not in skip and 'sha:'+sha(raw) not in seen,i)
   with Image.open(BytesIO(raw)) as im:
    if im.format!='JPEG' or max(im.size)>1100 or im.getexif().get(274,1)!=1:
     print(i,'orientation or format');continue
    im.load()
    save(p,raw)
    save(receipt,canonical(dict(source=s,sha256=sha(raw),size=list(im.size),bytes=len(raw))))
  r=json.loads(receipt.read_bytes())
  require(r['source']==s and r['sha256'] not in skip and 'sha:'+r['sha256'] not in seen,i)
  raw=pinned(p,r['sha256'])
  require(len(raw)==r['bytes'] and list(Image.open(BytesIO(raw)).size)==r['size'],i)
  records.append(r)
  if fetch:print(i,r['size'],r['bytes'])
 return records
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])



