"""Compare development candidates to known source groups and render development-only sheets."""
import sys,json,re
from bronze_field import root,pool,Path,pinned,sha,require,Image,BytesIO,guard,download,save,canonical
def rows():
 for name,pin in [('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'),('bronze-detail-20261219','8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a')]:
  for row in json.loads(pinned(Path('Reports')/name/'binding.json',pin))['records']:
   if 'gt' not in row:continue
   s=row['source']
   path=Path(s['meta']) if 'profile' in s else pool/s['meta']
   t=next(v for v in json.loads(pinned(path,s['metadataHash']))['query']['pages'] if v['pageid']==s['id'])
   yield row,t['imageinfo'][0]
from PIL import ImageDraw
from materialize_six_candidates import target
from urllib.parse import unquote
from math import radians,cos,sin,asin,sqrt
import unicodedata,time
dest=root/'nature-check-20261219'
report=Path('Reports')/dest.name
pins={178297200:'e1bea87d8b0d715d3c62574358ec48eb0bd367dde22ed6f1f05994992728cf62',
      52334821:'5d5bed58be29f3924c787318c554315e4049d53c62e7861d98c748b117bdf8a8',
      122568308:'d07717575ad641353338e9d67c62416446743e3d5989babf1b16de17f3ab0b3a'}
sites={183153948:['tuscany','toscana'],178297200:['schipborg','drentsche aa'],93659342:['warmelo'],
       80043303:['orcia','Q62075474'],8822830:['kastanjeboom'],52334821:['persikov'],48391767:['manova'],
       158488281:['goethe','weimar'],122568308:['augsburg','dombrunnen','simpert'],
       13577587:['animals in war','898954','419448','park lane']}
def normal(s):
 return re.sub('[^a-z0-9]+','',unicodedata.normalize('NFKD',unquote(s)).lower())
def coords(e):
 try:return [float(e[k]['value']) for k in ['GPSLatitude','GPSLongitude']]
 except (KeyError,TypeError,ValueError):return None
def distance(a,b):
 x,y=map(radians,a)
 u,v=map(radians,b)
 return round(12742000*asin(sqrt(sin((x-u)/2)**2+cos(x)*cos(u)*sin((y-v)/2)**2)))
def build(fetch=False):
 data=json.loads(pinned(Path('Reports/six-ready-20261219/manifest.json'),'287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'))
 credits={t['key']:t for t in json.loads(pinned(Path('Reports/six-history-20261219/credits.json'),'dc27bb2691f4e226323cbd8065476dff737d608ea721a2efebbf57f3a8224a32'))}
 meta={}
 for pattern in ['tree-*','statue-*','rider-*','pose-*','pack-*','distance-*','confusers-*']:
  for p in sorted(root.glob(pattern+'/meta-*.json')):
   for v in json.loads(p.read_bytes()).get('query',{}).get('pages',[]):
    if 'imageinfo' in v:
     t=v['imageinfo'][0]
     meta[unquote(t['descriptionurl'])]=t['extmetadata']
 photos={}
 names={}
 gps={}
 for r in data['records']:
  key=r['key']
  if not key.startswith(('tree/','statue/')):continue
  t=credits[key]
  page=unquote(t['page'] or '')
  e=meta.get(page,{})
  names[key]=normal(page+' '+' '.join(e.get(k,{}).get('value','') for k in ['ImageDescription','Categories','ObjectName']))
  if coords(e):gps[key]=coords(e)
  active='tree' if key.startswith('tree/') else 'statue'
  lab=r['path'].replace('/images/','/labels/')[:-4]+'.txt'
  cls=data['classes'][active].index('Tree' if active=='tree' else 'BronzeBeast')
  if any(int(l.split()[0])==cls for l in pinned(target/lab,data['files'][lab]).splitlines()):
   photos[key]=r['path']
 require(len(photos)==103 and len(names)==185,'coverage')
 sheets=[]
 for j,(key,f) in enumerate(photos.items()):
  if j%36==0:sheet=Image.new('RGB',(960,840),'#111111')
  with Image.open(BytesIO(pinned(target/f,data['files'][f]))) as im:
   im.thumbnail((158,121))
   x,y=j%6*160,j%36//6*140
   sheet.paste(im,(x,y))
   ImageDraw.Draw(sheet).text((x,y+121),str(j)+' '+key.split('/')[1][:18],fill='white')
  if j%36==35 or j==len(photos)-1:
   buf=BytesIO()
   sheet.save(buf,format='JPEG',quality=91)
   save(dest/f'sheet{j//36}.jpg',buf.getvalue())
   sheets.append(sha(buf.getvalue()))
 results={}
 for r,t in rows():
  i=r['source']['id']
  if i in pins:
   p=dest/f'{i}.jpg'
   if fetch and not p.exists():
    guard()
    time.sleep(3)
    b=download(r['source']['url'].replace('/500px-','/960px-'),950000)
    require(sha(b)==pins[i],i)
    save(p,b)
   pinned(p,pins[i])
  a=coords(t['extmetadata'])
  nearest=min(((distance(a,b),key) for key,b in gps.items()),default=None) if a else None
  hits={k:[w for w in sites[i] if normal(w) in text] for k,text in names.items()}
  results[str(i)]=dict(terms=sites[i],hits={k:v for k,v in hits.items() if v},closestMetresAndKey=nearest,hasGPS=bool(a))
  print(i,results[str(i)]['hits'],nearest)
 print(len(gps),len(photos))
 save(report/'checks.json',canonical(dict(candidates=results,zoom={str(i):v for i,v in pins.items()},keys=list(photos),sheets=sheets,compared=len(names),gpsRecords=len(gps))))
if __name__=='__main__':build(sys.argv[1:]==['--fetch'])
