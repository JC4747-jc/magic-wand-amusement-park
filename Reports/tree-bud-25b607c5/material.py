from pathlib import Path
import json,hashlib,math
d=Path(__file__).resolve().parent
e=json.loads((d/'evidence.json').read_bytes())
def table(n,key):
 raw=(d/n).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==key
 return [s.split('\t') for s in raw.decode().splitlines()]
motion=table('motion.tsv',e['motion']['tsv'])
mats=table('material.tsv',e['material'])
assert len(motion)==len(mats)==sum(e['motion']['counts'])
def smooth(x):
 x=min(1,max(x,0))
 return x*x*(3-2*x)
def target(x):
 x=(x%1)*4
 spring=1-smooth(x/.8)
 back=smooth(2*x-7)
 frost=smooth((x-2.55)/.45)
 cold=smooth(x-2)
 coverage=((1-.55*spring)*(1-cold)+.025*cold)*(1-back)+.45*back
 fresh=.94*max(1-smooth((x-.42)/.52),back)
 bud=smooth((x-.09)/.4)*(1-smooth(x-1))
 shade=[a+(b-a)*bud for a,b in zip([1,.47,.64],[.51,.96,.39])]
 autumn=.92*smooth(x-1)*(1-back)
 mix=fresh+autumn
 late=[a+(b-a)*frost for a,b in zip([.95,.48,.08],[.61,.78,.88])]
 return [coverage,mix]+[(fresh*a+autumn*b)/mix if mix>.00001 else a for a,b in zip(shade,late)]
# The tint is irrelevant at zero influence. Compare weighted RGB across the seam.
def effective(m):
 coverage,mix,*rgb=m
 return [coverage,mix]+[mix*c for c in rgb]
summary=[]
for group in [0,1,2,3,5,6,7,8]:
 k=group%5
 g=[(r,list(map(float,s[1:]))) for r,s in zip(motion,mats) if r[2]==str(group)]
 assert len(g)>=6
 assert len(g)==e["motion"]["counts"][group]
 errors=[]
 for r,m in g:
  errors.append(max(abs(a-b) for a,b in zip(effective(m),effective(target(float(r[4]))))))
 assert max(errors)<.0002,(k,max(errors))
 assert any(k/4+.07<float(r[4])<k/4+.18 for r,m in g)
 mid=min(g,key=lambda item:abs(float(item[0][4])-(k+.5)/4))
 summary.append(dict(transition=group,mid=mid[0][0],progress=mid[0][4],maxError=max(errors),endCoverage=g[-1][1][0]))
assert all(r[0]==s[0] for r,s in zip(motion,mats))
assert all(float(s[1])==1 for r,s in zip(motion,mats) if r[1]=='Willow')
assert mats[0][1:]==mats[sum(e['motion']['counts'][:4])-1][1:]
assert mats[0][1:]==mats[-1][1:]
points=[effective(target(i/40000)) for i in range(40001)]
delta=max(max(abs(x-y) for x,y in zip(a,b)) for a,b in zip(points,points[1:]))
assert delta<.0003 and points[0]==points[-1]
assert len({s["mid"] for s in summary})==8
report=dict(measured=summary,modelMaxStep=delta,modelSteps=40000)
(d/'transition.json').write_text(json.dumps(report,indent=2))
print(report)