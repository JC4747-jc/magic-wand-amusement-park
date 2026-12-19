"""Local review for the eight new, unassigned photographs."""
from field_three import *
from materialize_six_candidates import template,verify
from review_six_674 import intake

page=dest/'review.html'
pin='8e4b669c30ff05e0ac01010f0e328acd6710ee379b3784294c2151b6eb7e0408'
def build():
 doc=json.loads(pinned(out/'binding.json',pin))
 pinned(dest/'review.jpg',doc['review'])
 base=root/'six-review-716.html'
 pinned(base,'b42b3e8eab3635a236625acfcb7cfff0784ecce6d58689b52723385754a1e921')
 head,old,tail=template(base)
 rows=[]
 for r in doc['records']:
  s=r['source']
  i=s['id']
  image=(dest/f'{i}.jpg').resolve()
  pinned(image,r['sha256'])
  label=out/'labels'/s['profile']/f'commons-{i}.txt'
  if 'hold' in r:
   require(not label.exists(),i)
   continue
  row=dict(key=s['profile']+'/commons-'+str(i),profile=s['profile'],role='held',split='held',source=s['author'],
           image=r['sha256'],label=r['label'],gt=r['gt'],size=r['size'],url=image.as_uri())
  verify(pinned(label,r['label']),row)
  rows.append(row)
 require(len(rows)==8 and sum(len(x['gt']) for x in rows)==12,'scope')
 data=dict(pin=pin,rows=rows,notes={},membership={})
 head=head.replace('716 条 · 713 张','蜘蛛、整树与桌椅 · 8 张 · 12 框').replace(' · 716',' · 蜘蛛、整树与桌椅')
 head=re.sub('<option value="(?:train|valid|errors|raw)">.*?</option>','',head)
 head=head.replace('先记录判断，再看回放','仅显示候选标注')
 tail=re.sub(r'const replay=.*','const replay={};',tail)
 tail=re.sub(r'const titles=.*',"const titles={bugs:'蜘蛛',tree:'整树',room:'桌椅'};",tail)
 tail=re.sub(r'const scope=.*',"const scope={held:'待复核 · 未分组'};",tail)
 tail=tail.replace('six-review-716.json','field-three-review.json')
 raw=(head+'const data='+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+tail).encode()
 save(page,raw)
 require(template(page)[1]==data,'roundtrip')
 print(sha(raw))
 return data
if __name__=='__main__':print(intake(build(),list(map(Path,sys.argv[1:]))))



