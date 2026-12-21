from pathlib import Path
import json,hashlib,subprocess,shutil,sys
from PIL import Image
d=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=load(d/'old-evidence.json')
new=load(d/'evidence.json')
assert new['parent']==old['parent'] and new['actor']==old['actor']
assert old['tree']==hashlib.sha256(subprocess.check_output(['git','show',new['parent']+':Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'])).hexdigest()
assert (d/'old-routes.cs.txt').read_bytes().replace(b'all.Length==5',b'all.Length==11').splitlines()==(d/'routes.cs.txt').read_bytes().splitlines()
assert old['faceChanges'][2][1]<5 and min(c[1] for c in new['faceChanges'])>100
assert all(c[1]>3 for name,c in new['components'] if name in ['Tree eye','Tree pupil','Tree smile'])
assert max(new['interruptMaxStep'])<3
run=d.name+'-SeasonTree-v'+sys.argv[1]
lab=d/run
log=d.parent/'tree-effect-review-20261120'/run
stats=load(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
season=load(lab/'source-input.json')['payloadFiles']
bridge=load(d/new['run']/'source-input.json')['payloadFiles'][:-2]
editor='Assets/Editor/HciSeasonTreeChecks.cs'
assert len(bridge)==len(season)==1858
assert [b['path'] for a,b in zip(bridge,season) if a!=b]==[editor]
assert next(x['sha256'] for x in season if x['path']==editor)==sha(Path(editor))
assert next(x['sha256'] for x in bridge if x['path']==editor)==new['editor']
assert new['tree']==sha(Path('Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'))
project=Path('D:/MagicMRSourceCandidate/20261120')
assert load(d.parent/'android-stereo-light-20261221'/'before.json')=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
out=project/('.codex-tmp/hci-season-tree-'+run)
assert (out/'result.txt').read_text().startswith('PASS: saved ParkTree natural mode')
dest=d/'seasons'
dest.mkdir(exist_ok=True)
for p in out.iterdir():
 if p.suffix in {'.txt','.png','.tsv'}:shutil.copyfile(p,dest/p.name)
for p in dest.glob('*.png'):
 with Image.open(p) as im:im.verify()
print(len(list(dest.glob('*.png'))),new['faceChanges'])
record=dict(run=run,editor=sha(Path(editor)),tree=new['tree'],ram=stats['samples'] and min(s['freeRAMGiB'] for s in stats['samples']),elapsed=stats['seconds'],files={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log']})
(d/'season-check.json').write_text(json.dumps(record,indent=2)+'\n')
