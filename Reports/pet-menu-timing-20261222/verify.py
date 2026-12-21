from pathlib import Path as P
from statistics import median
from itertools import combinations
import sys,hashlib,json,subprocess,shutil
d=P(__file__).parent
project=P('D:/MagicMRSourceCandidate/20261120')
base=d.parent/'android-reentry-20261222'
prod='d28eaff1ad27eed3ab4d39c5ebabcc1168641282'
actor='Assets/Scripts/MagicMR/ParkActor.cs'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
subprocess.run([sys.executable,'-B',str(base/'verify_inputs.py'),prod],stdout=subprocess.DEVNULL,check=True)
before=read(base/'before.json')
assert len(before)==1840 and before=={x.relative_to(project).as_posix():sha(x) for f in ('Assets','ProjectSettings','Packages') for x in (project/f).rglob('*') if x.is_file()}
source={actor:sha(d/'PetActor.cs.txt')}
report=dict(parent=prod,source=source,restored=len(before),runs={})
prior=d.parent/'pet-readability-20261222/evidence.json'
assert sha(prior)=='fe6cc547721e4cd7c599034c9d8766bc28f2e9fde8be9279dbd6995cc34b490d'
report['runs']['before']=read(prior)['runs']['before']
for version,kind in [(int(sys.argv[1]),'after')]:
 run=d.name+'-BridgeRoutes-v'+str(version)
 out=project/'.codex-tmp'/('park-bridge-route-checks-'+run)
 manifest=d/run/'source-input.json'
 log=d.parent/'park-bridge-routes-20261122'/run
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['launcherSha256'].lower()==sha(d/'pet_bounded.ps1')
 assert res['sourceMetadataSha256'].lower()==sha(manifest)
 expected=read(base/'candidate-input.json')['payloadFiles']
 if kind=='after':next(x for x in expected if x['path']==actor)['sha256']=source[actor]
 for ext,n in [('', 'reach-routes.cs.txt'),('.meta','routes.meta.txt')]:
  expected.append(dict(path='Assets/Editor/ParkBridgeRouteChecks.cs'+ext,sha256=sha(d/n)))
 assert expected==read(manifest)['payloadFiles']
 assert 'returned from both Pet presets' in (out/'result.txt').read_text()
 rows=lambda tag:[l.split('\t') for l in (out/(tag+'.tsv')).read_text().splitlines()]
 assert [x[2] for x in rows('casts')]==['Appearance','Agency','Rule','Deconstruction']*2
 assert len(rows('states'))==8 and len(rows('timeline'))==34
 assert len(rows('hearts'))==288
 metrics={}
 for animal in ['Cat','Dog']:
  for phase in ['before','early','peak','mid','end','cleared']:
   tag=animal+'-D-'+phase
   data=[x for x in rows('hearts') if x[0]==tag]
   assert [int(x[1]) for x in data]==list(range(24))
   if phase=='cleared':assert all(x[2]=='False' for x in data)
   if phase not in ['peak','mid','end']:continue
   assert all(x[2]=='True' for x in data)
   boxes=[list(map(float,x[3:])) for x in data[::3]]
   assert all(0<x<=X<768 and 0<y<=Y<432 and z>0 for x,X,y,Y,z,_ in boxes)
   overlaps=sum(min(X,B)>max(x,b) and min(Y,C)>max(y,c) for (x,X,y,Y,*_),(b,B,c,C,*_) in combinations(boxes,2))
   age=float(next(x[3] for x in rows('timeline') if x[0]==tag))
   metrics[tag]=dict(width=round(median(X-x for x,X,*_ in boxes),2),overlaps=overlaps,age=age)
   if phase=='mid':shutil.copyfile(out/(tag+'.png'),d/(kind+'-'+animal+'.png'))
 for n in ['hearts.tsv','timeline.tsv','states.tsv','casts.tsv']:shutil.copyfile(out/n,d/(kind+'-'+n))
 report['runs'][kind]=dict(run=run,time=res['checkedAtUtc'],metrics=metrics,hashes={p.name:sha(p) for p in [manifest,log/'unity.log',log/'resources.json',d/'run.ps1',d/'pet_bounded.ps1',d/'reach-routes.cs.txt',*out.glob('*.tsv'),*out.glob('*.png')]})
 print(kind,metrics)
for k,m in report['runs']['after']['metrics'].items():
 ref=report['runs']['before']['metrics'][k]
 assert m['overlaps']==0,k
 assert abs(m['age']-ref['age'])<.05
 if k.endswith(('mid','end')):assert m['width']>ref['width'] and m['overlaps']<=ref['overlaps'],k
(d/'evidence.json').write_bytes(json.dumps(report,indent=2).encode())
