from pathlib import Path
import json,hashlib,subprocess,shutil,sys
from PIL import Image
d=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
new=load(d/'evidence.json')
run=d.name+'-StatuePlayback-v1'
lab=d/run
log=d.parent/'statue-effect-review-20261120'/run
stats=load(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
playback=load(lab/'source-input.json')['payloadFiles']
bridge=load(d/new['run']/'source-input.json')['payloadFiles'][:-2]
assert len(bridge)==1858 and bridge==playback
project=Path('D:/MagicMRSourceCandidate/20261120')
assert load(d.parent/'android-stereo-light-20261221'/'before.json')=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
out=project/('.codex-tmp/hci-statue-playback-'+run)
assert (out/'result.txt').read_text().startswith('PASS: saved ParkStatue full-body human')
dest=d/'playback'
dest.mkdir(exist_ok=True)
for p in out.iterdir():
 if p.suffix in {'.txt','.png','.csv'}:shutil.copyfile(p,dest/p.name)
for p in dest.glob('*.png'):
 with Image.open(p) as im:im.verify()
print(len(list(dest.glob('*.png'))),run)
record=dict(run=run,rig=new["rig"],ram=stats['samples'] and min(s['freeRAMGiB'] for s in stats['samples']),elapsed=stats['seconds'],files={p.name:sha(p) for p in [lab/'source-input.json',log/'resources.json',log/'unity.log']})
(d/'playback.json').write_text(json.dumps(record,indent=2)+'\n')


