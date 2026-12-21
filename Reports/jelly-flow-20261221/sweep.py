# Local-space horizontal centreline check, motion strength 1
from math import sin,cos,pi
from itertools import combinations
from pathlib import Path
import json
def smooth(a,b,t):
 v=max(0,min(1,(t-a)/(b-a)))
 return v*v*(3-2*v)
def center(arm,t,phase,new):
 a=arm*pi*.5+.35
 wave=phase-t*4.6
 pulse=1-sin(phase)*.07
 bend=sin(t*2.7+arm*.7)*.025*t
 r=(.012+t*.045+sin(t*4.5+arm)*.018*t)*pulse+t*t*sin(wave+.35*sin(a))*.018
 c=bend*pulse+t*t*sin(2*wave+a)*.006+smooth(.68,1,t)*.010*sin(wave+a)
 if new:
  r+=smooth(.04,.74,t)*.035
  c+=smooth(.04,.74,t)*(.007*sin(wave+arm*pi*.5)-bend*.82)
 return complex(r,c)*complex(cos(a),sin(a))
result={}
for new in (False,True):
 sep=[]
 for step in range(120):
  phase=step*pi/60
  for row in range(49):
   arm=[center(i,row/48,phase,new) for i in range(4)]
   if not row:assert arm==[center(i,0,phase,False) for i in range(4)]
   if 16<=row<=42:sep.append(min(abs(a-b) for a,b in combinations(arm,2)))
 result[str(new)]=dict(minimum=min(sep),mean=sum(sep)/len(sep))
print(result)
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
