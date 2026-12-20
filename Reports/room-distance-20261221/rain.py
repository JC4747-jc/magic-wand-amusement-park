from pathlib import Path
from PIL import Image
import hashlib,json,math,statistics,sys
d=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tags=sys.argv[1:]
sheet=Image.new('RGB',(1120,200*len(tags)))
result={}
for row,tag in enumerate(tags):
 trace=d/(tag+'-trace.txt')
 e=json.loads((d/(tag+'-checks.json')).read_bytes())
 assert sha(trace)==e['hashes']['trace.txt']
 root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-'+e['run'])
 lines=trace.read_text().splitlines()
 assert 'Room D blocked before ceiling confirmation' in lines
 views=[l.split() for l in lines if l.startswith('RainView ')]
 assert [v[1] for v in views if float(v[2])<0]==['recast-7.png','break-clear-0.png','break-clear-1.png','rain-expired.png']
 for _,name,t,num,replies in views:
  assert sha(root/name)==e['hashes'][name]
  if float(t)<0:assert int(num)==0
  if float(t)>1.5:assert int(num)>=18,(name,num)
 views=[v for v in views if v[1].startswith('rain-')]
 assert len(views)>=29 and views[-1][1]=='rain-expired.png' and views[-1][3]=='0'
 frames=[];metrics=[];last={};wraps=0
 for _,name,t,num,replies in views:
  assert sha(root/name)==e['hashes'][name]
  im=Image.open(root/name).convert('RGB')
  assert im.size==(640,640)
  frames.append(im.crop((312,130,592,410)).resize((560,560),Image.Resampling.LANCZOS))
  items=[l.split() for l in lines if l.startswith('Sweet '+name+' ')]
  centers=[]
  for _,_,i,x,y,drop,width in items:
   x,y,drop,width=map(float,[x,y,drop,width])

   assert .019<drop<.31 and width<=.0491
   if last.get(i,0)>drop+.01:wraps+=1
   last[i]=drop
   if width>=.03:
    assert 322<640*x<582 and 140<640*(1-y)<400
    centers.append((640*x,640*y))
  if float(t)<1.2:continue
  assert len(items)==24
  distances=[math.dist(a,b) for n,a in enumerate(centers) for b in centers[:n]]
  metrics.append([name,len(centers),sum(v<9 for v in distances),round(min(distances),2)])
 assert len(metrics)>=13 and wraps>=16
 for col,t in enumerate([.45,1.25,1.9,2.5]):
  n=min(range(len(views)-1),key=lambda i:abs(float(views[i][2])-t))
  sheet.paste(frames[n].crop((0,0,560,400)).resize((280,200)),(280*col,row*200))

 if row==0:
  assert views[0][3]=='0' and max(int(v[3]) for v in views)>=20
  print('first visible',next(v for v in views if int(v[3])>0))
 result[tag]=dict(frames=len(views)-1,returns=wraps,meanLarge=statistics.mean(x[1] for x in metrics),meanNear=statistics.mean(x[2] for x in metrics),minSeparation=min(x[3] for x in metrics),maxDelayOver100=e['maxLoggedHandGap'],responses=e['responses'],ram=e['minFreeGiB'])
 print(tag,result[tag])
 result[tag]['samples']=metrics
 if tag==tags[-1]:
  times=[float(v[2]) for v in views[:-1]]
  frames.pop()
  durations=[round(1000*(v-u)) for u,v in zip(times,times[1:])]+[100]
  assert all(t>0 for t in durations)
  frames[0].save(d/'candy.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2)
sheet.save(d/'comparison.png')
(d/'rain.json').write_text(json.dumps(result,indent=2)+'\n')
