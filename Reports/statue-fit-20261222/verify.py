from pathlib import Path as P
import hashlib,json,shutil
d=P(__file__).resolve().parent
base=d.parent/'android-pet-menu-20261222'
project=P('D:/MagicMRSourceCandidate/20261120')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
assert read(base/'before.json')=={p.relative_to(project).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (project/folder).rglob('*') if p.is_file()}
e={}
for v,src in [(1,'Actor.cs.txt')]:
 tag=d.name+'-BridgeRoutes-v'+str(v)
 out=project/'.codex-tmp'/('park-bridge-route-checks-'+tag)
 logs=d.parent/'park-bridge-routes-20261122'/tag
 manifest=d/tag/'source-input.json'
 res=read(logs/'resources.json')
 assert res['passed'] and not res['guardStop'] and sha(manifest)==res['sourceMetadataSha256'].lower()
 assert sha(d/'bounded.ps1')==res['launcherSha256'].lower()
 expected=read(base/'candidate-input.json')['payloadFiles']
 next(x for x in expected if x['path']=='Assets/Scripts/MagicMR/ParkActor.cs')['sha256']=sha(d/src)
 for ext,n in [('', 'routes.cs.txt'),('.meta','routes.meta.txt')]:
  expected.append(dict(path='Assets/Editor/ParkBridgeRouteChecks.cs'+ext,sha256=sha(d/n)))
 assert expected==read(manifest)['payloadFiles']
 assert [l.split('\t')[2] for l in (out/'casts.tsv').read_text().splitlines()]==['Appearance','Agency','Rule','Deconstruction','Deconstruction']*2
 rows=[x.split('\t') for x in (out/'lotus.tsv').read_text().splitlines()]
 anchors=[x.split('\t') for x in (out/'anchors.tsv').read_text().splitlines()]
 assert len(rows)==48 and len(anchors)==8
 widths=[]
 names=[s+'-'+m+'-Statue-D'+p for s in ['Statue','BronzeBeast'] for m in ['preview','fit'] for p in ['','-open']]
 for i,(tagname,c,a,r,t) in enumerate(anchors):
  assert tagname==names[i] and (float(t)==1 if i%2 else 0<float(t)<.5)
  if '-fit-' in tagname: assert c==a=='(0.3800, 0.8376, 1.3900)' and float(r)==.6
  else: assert c=='(0.1790, 0.8676, 1.2018)' and a=='(0.1500, 0.8676, 0.4000)' and float(r)==.4
 for i,(name,n,b,x,X,y,Y,z) in enumerate(rows):
  assert name==names[i//6] and int(n)==i%6
  assert 0<float(x)<float(X)<1 and 0<float(y)<float(Y)<1 and float(z)>0
  if name.endswith('-open'):
   assert float(b)>.99
   widths.append((float(X)-float(x))*768)
 for file in ['anchors.tsv','lotus.tsv','casts.tsv','states.tsv',*sorted(p.name for p in out.glob('*open.png'))]:
  shutil.copyfile(out/file,d/file)
 e[tag]=dict(time=res['checkedAtUtc'],actor=sha(d/src),minWidth=round(min(widths),2),maxWidth=round(max(widths),2),hashes={p.name:sha(p) for p in [manifest,logs/'resources.json',logs/'unity.log',d/'routes.cs.txt',d/'run.ps1',d/'verify.py',d/'bounded.ps1',*out.glob('*.tsv'),*out.glob('*.png')]})
 print(v,min(widths),max(widths))
(d/'evidence.json').write_bytes(json.dumps(e,indent=2).encode())