from pathlib import Path
import json, hashlib, subprocess
d=Path(__file__).resolve().parent
report={}
for stem in ['baseline-','']:
 e=json.loads((d/(stem+'evidence.json')).read_bytes())
 if stem:
  assert e['actor']==hashlib.sha256(subprocess.check_output(['git','show',e['parent']+':Assets/Scripts/MagicMR/ParkActor.cs'])).hexdigest()
  base=e
 else:
  assert e['hashes']['routes.cs.txt']==base['hashes']['routes.cs.txt'] and e['tree']==base['tree']
  assert e['actor']==hashlib.sha256(Path('Assets/Scripts/MagicMR/ParkActor.cs').read_bytes()).hexdigest()
 data={}
 for line in (d/(stem+'lash.tsv')).read_text().splitlines():
  t,drift,*values=map(float,line.split())
  assert len(values)==5 and drift<.0001
  assert data.setdefault(t,values)==values
 times=list(data)
 gaps=[b-a for a,b in zip(times,times[1:])]
 assert min(gaps)>0 and max(gaps)<.04 and times[0]<.05 and times[-1]>=2.44
 stats=[]
 for vals in zip(*data.values()):
  peak=max(vals)
  k=vals.index(peak)
  step=max(abs(a-b) for a,b in zip(vals,vals[1:]))
  stats.append([min(vals[:k]),peak,times[k],min(vals[k:]),vals[-1],round(step,4)])
  if not stem:
   assert -12.01<=min(vals[:k])<-11.8 and 27.5<peak<=28.01
   assert -9.01<=min(vals[k:])<-8.8 and abs(vals[-1])<.01 and step<8
   assert 3.8<max(y for t,y in zip(times,vals) if 1.38<t<1.75)<=4.01
   assert -1.51<=min(y for t,y in zip(times,vals) if 1.77<t<2.14)<-1.4
 if not stem:
  assert all(.02<b[2]-a[2]<.07 for a,b in zip(stats,stats[1:]))
 assert stats==e['motionStats']
 report[stem or 'current']=dict(uniqueTimes=len(times),maxInterval=round(max(gaps),5),angles=stats)
(d/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
