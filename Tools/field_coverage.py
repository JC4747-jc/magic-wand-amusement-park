"""Audit three independent queues using metadata and label files only."""
from collections import Counter,defaultdict
import json,sys
from io import BytesIO
from zipfile import ZipFile
from materialize_six_candidates import require,Path,sha,canonical,pinned,save,CLASSES
from check_blind_return import check,unique
from audit_review_sources import aliases
from score_six_boxes import iou
root=Path('.codex-tmp/yolo-training')
out=Path('Reports/field-110-20261219')
def read(p,h):
 return json.loads(pinned(Path('Reports')/p,h),object_pairs_hook=unique)

def decode(raw,profile,size):
 w,h=size
 result=[]
 for line in raw.splitlines():
  n,*coords=line.split()
  require(n.isdigit() and int(n)<len(CLASSES[profile]),'class')
  x,y,u,v=map(float,coords)
  edges=[x-u/2,y-v/2,x+u/2,y+v/2]
  require(u>0 and v>0 and all(-1e-6<=a<=1.000001 for a in edges),'bounds')
  result.append([CLASSES[profile][int(n)],*[a*b for a,b in zip(edges,[w,h,w,h])]])
 return result

def inventory():
 old=read('six-blind-queue-20261218/queue.json','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b')
 new=read('field-groups-20261219/queue.json','ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda')
 lock=read('six-test-lock-20261218/test.json','69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
 scope=read('six-evaluation-scope-20261218/plan.json','67967adf5b647cb62d43e7c464c1b100ee5c5da7cb3159e50ddcc4730e676b3a')
 require(CLASSES==lock['names'] and all(CLASSES[p]==v for p,v in new['names'].items()),'class order')
 extra=read('sofa-field-20261219/queue.json','263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad')
 require(extra['names']=={'room':CLASSES['room']},'room class order')
 queues=(old,new,extra)
 require(len({q['version'] for q in queues})==3 and [len(q['mapping']) for q in queues]==[92,12,6],'queues')
 queue={t['key']:t for q in queues for t in q['mapping']}
 require(len(queue)==len({t['hash'] for t in queue.values()})==110 and not set(queue)&set(scope['excluded']),'scope')
 labels={}
 tokens={}
 groups={}
 def add(k,d,photo,raw,group):
  t=queue[k]
  require(k not in labels and photo==t['hash'] and photo not in scope['excluded_hashes'],k)
  if raw is not None:
   require(sha(raw)==d.get('label_sha256',d.get('label')),k)
   boxes=decode(raw,k.split('/')[0],t['size'])
   if 'classes' in d:require(Counter(b[0] for b in boxes)==Counter(d['classes']),k)
  else:boxes=None
  labels[k]=boxes
  groups[k]=group
  tokens[k]=aliases([photo,d.get('author'),d.get('page'),d.get('source_sha256'),d.get('source_group'),d.get('account','').rstrip('/').split('/')[-1]]+d.get('aliases',[]))|set(d.get('identities',[]))|{'id:'+k.split('/')[1]}
 with ZipFile(root/'six-active-20261218.zip') as z:
  for r in lock['records']:
   k=r['profile']+'/'+r['id']
   if k in scope['pending_metadata']:
    require('/test/labels/' in r['label'] and r['label'].endswith('.txt'),k)
    add(k,r,r['image_sha256'],z.read(r['label']),'legacy')
 require(set(labels)==set(scope['pending_metadata']) and len(labels)==63,'legacy')
 base=root/'six-open-intake-20261218'
 for r in json.loads(pinned(base/'intake.json','1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8'))['records']:
  p='plant' if r['boxes'][0][0]==4 else 'room'
  k=p+'/'+r['id']
  add(k,r,r['sha256'],(base/p/'labels'/(r['id']+'.txt')).read_bytes(),'open')
  for b,(c,_,x,X,y,Y) in zip(labels[k],r['boxes'],strict=True):
   require(b[0]==CLASSES[p][c%4] and max(abs(a/v-e) for a,v,e in zip(b[1:],r['size']*2,[x,y,X,Y]))<1e-8,k)
 for r in read('six-blind-queue-20261218/reserve.json','c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11')['records']:
  require(r['annotation'] is None,'reserve')
  add(r['key'],r,r['sha256'],None,'unlabeled')
 field=read('field-groups-20261219/audit.json','28b78b28ca3e2e3ac12cf4a07b5a452fc6e79bb972f488bf110c2d71ea115640')
 with ZipFile(BytesIO(pinned(Path('Reports/field-groups-20261219/pending-labels.zip'),field['labels']))) as z:
  for k,r in field['groups'].items():
   add(k,r,r['image'],z.read(k.replace('/','/labels/')+'.txt'),'field')
 sofa=read('sofa-field-20261219/binding.json','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b')
 require(sofa['split'] is None and not sofa['training_approved'],'room quarantine')
 for r in sofa['records']:
  if 'hold' in r:continue
  s=r['source']
  k='room/commons-'+str(s['id'])
  require(s['profile']=='room' and r['size']==queue[k]['size'] and r['status']=='pending-review',k)
  raw=(Path('Reports/sofa-field-20261219/labels/room')/(k.split('/')[1]+'.txt')).read_bytes()
  add(k,dict(s,label=r['label']),r['sha256'],raw,'room_extra')
  for b,(name,xyxy) in zip(labels[k],r['gt'],strict=True):
   require(b[0]==name and max(abs(x-y) for x,y in zip(b[1:],xyxy,strict=True))<.0001,k)
 require({t['key'] for t in extra['mapping']}=={k for k,g in groups.items() if g=='room_extra'},'room boundary')
 require(labels.keys()==queue.keys(),'membership')
 require({t['key'] for t in new['mapping']}==field['groups'].keys(),'queue boundary')
 return queues,labels,tokens,groups

def summary():
 queues,labels,tokens,groups=inventory()
 dev=defaultdict(set)
 def register(k,parts):
  for t in aliases(parts)|{'id:'+k.split('/')[-1]}:dev[t].add(k)
 for r in read('six-history-20261219/credits.json','dc27bb2691f4e226323cbd8065476dff737d608ea721a2efebbf57f3a8224a32'):
  register(r['key'],[r['image'],r['original'],r['author'],r['page']])
 for g in read('indoor-fit-20261219/manifest.json','b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab')['groups']:
  for p in g['profiles']:register(p+'/'+g['group'],[g['author'],g['page'],g['image']])
 conflicts={}
 pairs=[]
 coverage=defaultdict(Counter)
 for k,t in tokens.items():
  hits={a:sorted(dev[a]) for a in t if a in dev}
  if hits:conflicts[k]=hits
  for u,s in tokens.items():
   if k<u and s&t:pairs.append([k,u,sorted(s&t)])
  counts=Counter(b[0] for b in labels[k] or [])
  for n,v in counts.items():
   coverage[n]['images']+=1
   coverage[n]['boxes']+=v
   coverage[n][groups[k]]+=v
 stats=dict(coverage=coverage,source_hits=conflicts,within=pairs,groups=Counter(groups.values()),
   unknown=sorted(k for k,v in labels.items() if v is None),background=sorted(k for k,v in labels.items() if v==[]),
   versions=[q['version'] for q in queues],inference_approved=False,independent_review_verified=False)
 return queues,labels,stats

def compare(reference,answer):
 if answer['status']=='hold':return dict(status='hold',submitted=answer['boxes'])
 if reference is None:return dict(status='new_annotation',submitted=answer['boxes'])
 boxes=answer['boxes']
 edges=[]
 for a in reference:
  ranked=sorted(((iou(a[1:],b[1:]),j) for j,b in enumerate(boxes) if a[0]==b[0]),reverse=True)
  edges.append([(j,v) for v,j in ranked if v>=.5])
 # Augmenting paths give maximum cardinality even for overlapping same-class boxes.
 match={}
 def visit(i,seen):
  for j,v in edges[i]:
   if j in seen:continue
   seen.add(j)
   if j not in match or visit(match[j][0],seen):
    match[j]=(i,v)
    return True
  return False
 for i in range(len(reference)):visit(i,set())
 used={i for i,_ in match.values()}
 pairs=[dict(original=i,review=j,iou=v) for j,(i,v) in sorted(match.items())]
 exact=len(match)==len(reference)==len(boxes) and all(
   max(abs(a-b) for a,b in zip(reference[i][1:],boxes[j][1:]))<.001 for j,(i,_) in match.items())
 return dict(status='same_coordinates' if exact else 'adjudicate',matches=pairs,
    unmatched_original=sorted(set(range(len(reference)))-used),
    unmatched_review=sorted(set(range(len(boxes)))-match.keys()),original=reference,submitted=boxes)

def reconcile(queues,labels,files):
 results={}
 for f in files:
  require(f.stat().st_size<=2000000,'file limit')
  raw=f.read_bytes()
  doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
  require(set(doc)=={'version','reviewer','answers'} and isinstance(doc['answers'],dict),'schema')
  q,=[q for q in queues if q['version']==doc['version']]
  for v in doc['answers'].values():require(set(v)=={'status','boxes'},'fields')
  check(doc,q,CLASSES)
  require(q['version'] not in results,'duplicate queue')
  records={t['key']:compare(labels[t['key']],doc['answers'][t['hash']]) for t in q['mapping']}
  results[q['version']]=dict(receipt=sha(raw),records=records,counts=Counter(r['status'] for r in records.values()))
 return dict(results=results,pending=[q['version'] for q in queues if q['version'] not in results],approved=False)

if __name__=='__main__':
 queues,labels,stats=summary()
 save(out/'coverage.json',canonical(stats))
 print(sha(canonical(stats)),sum(t['boxes'] for t in stats['coverage'].values()))
 if sys.argv[1:]:
  raw=canonical(reconcile(queues,labels,list(map(Path,sys.argv[1:]))))
  path=root/('adjudication-'+sha(raw)[:16]+'.json')
  save(path,raw)
  print(path)

