from pathlib import Path as P
import hashlib,json,csv,subprocess,sys
from PIL import Image
d=P('Reports/bugs-current-20261220')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=d.parent/'android-lake-20261220'
base=read(a/'before.json')
inputs=read(a/'candidate-input.json')['payloadFiles']
project=P('D:/MagicMRSourceCandidate/20261120')
head=read(d/'inventory.json')['heads']['mr/jc']['head']
subprocess.run([sys.executable,str(a/'verify_inputs.py'),head],check=True,stdout=subprocess.DEVNULL)
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
report={}
for name,folder in [('dance','dance'),('pixel','pixel'),('reward','outcome'),('natural','outcome-natural')]:
 run=d.name+'-bug'+name
 log=d.parent/'bug-effect-review-20261120'/run
 out=project/'.codex-tmp'/('hci-bug-'+folder+'-'+run)
 src=d/run/'source-input.json'
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(src)
 assert read(src)['payloadFiles']==inputs
 assert (out/'result.txt').read_text().startswith('PASS:')
 shots=sorted(out.glob('*.png'))
 assert len(shots)==dict(dance=16,pixel=8,reward=8,natural=4)[name]
 sheet=Image.new('RGB',(4*260,((len(shots)+3)//4)*180))
 for i,p in enumerate(shots):
  im=Image.open(p).convert('RGB')
  im.thumbnail((260,180))
  sheet.paste(im,((i%4)*260+(260-im.width)//2,(i//4)*180))
 sheet.save(d/(name+'.png'))
 measurements=(out/'measurements.txt').read_text().splitlines()
 stats={}
 if name!='pixel':
  with (out/('joint-trace.csv' if name=='dance' else 'joints.csv')).open() as f:rows=list(csv.DictReader(f))
  stats=dict(samples=len(rows),events=sum(x['actual']!='None' for x in rows),accepted=sum(x['accepted']=='True' and x['actual']!='None' for x in rows))
 print(name,stats,min(x['freeRAMGiB'] for x in res['samples']))
 report[name]=dict(stats=stats,measurements=measurements,minGiB=min(x['freeRAMGiB'] for x in res['samples']),hashes={p.name:sha(p) for p in [src,log/'resources.json',log/'unity.log',*out.glob('*.txt'),*out.glob('*.csv'),*shots]})
(d/'checks.json').write_text(json.dumps(dict(source=head,inputs=sha(a/'candidate-input.json'),runs=report),indent=2)+'\n')

