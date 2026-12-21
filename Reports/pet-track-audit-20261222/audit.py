from pathlib import Path
import sys,json,hashlib,collections
sys.path.insert(0,'Tools')
from score_six_boxes import iou,score
d=Path(__file__).resolve().parent
src=d.parent/'pet-history-20261221'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src/'checks.json')=='9f7496cde6fdd58e8d91cc3edb53f3d77e879ee9358ded2fc215fc61156783e5'
proof=read(src/'checks.json')
assert sha(Path('Tools/score_six_boxes.py'))==proof['score']
truth={}
for name,digest in proof['truthInputs'].items():
 if not name.endswith('truth.json'):continue
 assert sha(src.parent/name)==digest
 for c in read(src.parent/name)['clips']:
  for f in c['frames']:
   truth[c['subject']+'_'+str(f['frameIndex'])]=(c['species'],f['truth'])
assert len(truth)==60
def classify(items,label,box):
 def overlap(b):return iou(b['bbox'],box)
 strong=[x for x in items if x['confidence']>=.5]
 same=[x for x in strong if x['class']==label]
 good=[x for x in same if overlap(x)>=.5]
 wrong=[x for x in strong if x['class']!=label and overlap(x)>=.5]
 weak=any(x['confidence']<.5 and x['class']==label and overlap(x)>=.5 for x in items)
 status=('hit' if good else 'otherSpecies' if wrong else 'weak' if weak else 'offTarget' if same else 'noSameStrong')
 return dict(status=status,wrongOnTarget=len(wrong),weak=weak,fp=len(strong)-int(bool(good)),ids=[b['instance_id'] for b in good])
report={}
for model,e in proof['runs'].items():
 p=src/(src.name+'-736-'+model)/'rows.json'
 assert sha(p)==e['hashes']['rows.json']
 data=read(p)
 assert len(data)==210 and all(r['reply']['weights_sha256']==e['weights'] for r in data)
 observations={};counts=collections.Counter();total=[0,0,0]
 for j in range(10):
  rows=[r for r in data if r['session']==j]
  clip=rows[0]['source'].rsplit('_',1)[0]
  assert [r['source'] for r in rows]==[clip+'_'+str(i) for i in range(4,25)]
  history=[];last=None;species=[]
  for r in rows:
   k=r['source'];now=r['reply']['timestamp']
   if last is None or not 0<now-last<=650:history=[];species=[]
   last=now
   items=r['reply']['detections']
   strong=[x for x in items if x['confidence']>=.5]
   ids={(b['class'],b['instance_id']) for b in strong}
   assert len(ids)==len(strong)
   history=(history+[ids])[-3:]
   species=(species+[{x[0] for x in ids}])[-3:]
   if k not in truth:continue
   label,box=truth[k]
   s=classify(items,label,box)
   stable=set.intersection(*history) if len(history)==3 else set()
   s['stableHit']=any((label,i) in stable for i in s['ids'])
   s['stableWrong']=any((x['class'],x['instance_id']) in stable and x['class']!=label and iou(x['bbox'],box)>=.5 for x in strong)
   s['eligible']=len(history)==3
   if s['eligible'] and s['ids'] and not s['stableHit']:
    s['gap']='speciesAbsent' if any(label not in f for f in species) else 'idNotContinuous'
    counts[s['gap']]+=1
   other=score(['Cat','Dog'],[(label,box)],[(x['class'],x['confidence'],x['bbox']) for x in strong])
   a=[sum(o[t] for o in other.values()) for t in ['tp','fp','fn']]
   assert a==[int(s['status']=='hit'),s['fp'],int(s['status']!='hit')]
   total=[x+y for x,y in zip(total,a)]
   observations[k]=s
   counts[s['status']]+=1
   counts['stableHit']+=s['stableHit'];counts['stableWrong']+=s['stableWrong']
   counts['eligible']+=s['eligible'];counts['wrongOnTarget']+=s['wrongOnTarget']
   counts['eligibleHit']+=s['eligible'] and bool(s['ids'])
   counts['eligibleWrong']+=s['eligible'] and bool(s['wrongOnTarget'])
 assert total==e['raw']['labeled'] and set(observations)==set(truth)
 report[model]=dict(weights=e['weights'],rows=sha(p),totals=total,counts=dict(counts),frames=observations)
 print(model,total,dict(counts))
 print('stable wrong',[k for k,s in observations.items() if s['stableWrong']])
 print('unstable hits',[k for k,s in observations.items() if s['eligible'] and s['ids'] and not s['stableHit']])
(d/'attribution.json').write_text(json.dumps(report,indent=2)+'\n')
