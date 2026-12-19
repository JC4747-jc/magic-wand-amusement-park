from indoor_hard import root,aliases,signature,Path,json,save,canonical,sha,pinned,require,Image,BytesIO,urlsplit,url2pathname
from collect_six_reserve import guard
import html,re,time,requests,sys
def download(url,maximum):
 with requests.get(url,headers={'User-Agent':'MagicMR-bounded-training-data-review/1.0'},stream=True,timeout=(6,8),allow_redirects=False) as response:
  response.raise_for_status()
  require(response.status_code==200 and response.headers.get('Content-Type','').startswith('image/jpeg'),url)
  raw=response.raw.read(maximum+1)
  require(0<len(raw)<=maximum,url)
  return raw
dest=root/'bronze-field-20261219'
pool=root/'statue-beast-20261217'
out=Path('Reports')/dest.name
from materialize_six_candidates import plan
from windows_statue_training_policy import digest
def candidates():
 credits,_,rows,blind=plan()
 seen=set()
 for f in ['six-test-lock-20261218/test','six-active-20261218/index','six-blind-queue-20261218/reserve']:
  for r in json.loads(Path('Reports/'+f+'.json').read_bytes())['records']:
   seen.update(aliases([r.get(k) for k in ['author','page','image_sha256','sha256','source_page']]+r.get('aliases',[])))
   seen.add('id:'+r.get('id',r.get('key','')).split('/')[-1])
 for t in credits:seen.update(aliases([t['image'],t['original'],t['author'],t['page']]))
 for k,r in rows.items():
  seen.update(aliases([r['image'],r['source']]))
  seen.add('id:'+k.split('/')[-1])
 indoor=json.loads(pinned(Path('Reports/indoor-fit-20261219/manifest.json'),'b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab'))['groups']
 for r in indoor:seen.update(aliases([r['author'],r['image'],r['page']]))
 guard()
 known={t['sha256'] for t in json.loads((pool/'commons.json').read_bytes())['records']}
 cats=json.loads((pool/'categories.json').read_bytes())
 for p in sorted(pool.glob('meta-*.json')):
  for e in json.loads(p.read_bytes())['query']['pages']:
   i=e['pageid']
   if (pool/f'wiki-{i}.jpg').exists() or 'imageinfo' not in e:continue
   t=e['imageinfo'][0]
   ext=t['extmetadata']
   l=ext.get('LicenseUrl',{}).get('value','')
   if not re.fullmatch('https?://creativecommons.org/(licenses/by(-sa)?/[234].0|publicdomain/zero/1.0)/?',l):continue
   a=html.unescape(re.sub('<[^>]+>','',ext.get('Artist',{}).get('value',''))).strip()
   page=t['descriptionurl']
   if not a or (aliases([a,page])|{'id:commons-'+str(i)})&seen:continue
   cat=cats[str(i)]
   cf=pool/(cat+'.json')
   require(any(m['pageid']==i and m['title']==e['title'] for m in json.loads(cf.read_bytes())['query']['categorymembers']),i)
   u=t['thumburl'].split('?')[0]
   require(u.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')),u)
   yield dict(id=i,category=cat,categoryHash=digest(cf),meta=p.name,metadataHash=digest(p),title=e['title'],author=a,page=page,license=l,url=u),seen,blind|known

ids=[7864170,103819491,165932792,7763740,37913767,183546884,151002406]
def collect(fetch=False):
 sources={r['id']:(r,seen,skip) for r,seen,skip in candidates()}
 records=[]
 for i in ids:
  guard()
  r,seen,skip=sources[i]
  p=dest/f'{i}.jpg'
  receipt=dest/f'{i}.json'
  if not receipt.exists():
   require(fetch and not p.exists(),i)
   time.sleep(1)
   try: raw=download(r['url'],800000)
   except requests.RequestException as e:
    print(i,str(e)[:130])
    continue
   require(sha(raw) not in skip and 'sha:'+sha(raw) not in seen,i)
   with Image.open(BytesIO(raw)) as im:
    require(im.format=='JPEG' and max(im.size)<=1100 and im.getexif().get(274,1)==1,i)
    im.load()
    save(p,raw)
    save(receipt,canonical(dict(source=r,sha256=sha(raw),size=list(im.size),bytes=len(raw))))
  t=json.loads(receipt.read_bytes())
  require(t['source']==r and t['sha256'] not in skip and 'sha:'+t['sha256'] not in seen,i)
  raw=pinned(p,t['sha256'])
  require(len(raw)==t['bytes'] and list(Image.open(BytesIO(raw)).size)==t['size'],i)
  records.append(t)
  print(i,t['size'],t['bytes'])
 return records
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])

