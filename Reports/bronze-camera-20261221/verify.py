from pathlib import Path as P
import hashlib,json,subprocess,shutil
import numpy as np
from PIL import Image
d=P(__file__).resolve().parent
base=d.parent/'android-plant-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
parent='e2529dfaba6ca4b31580623ac4eba73abb3e1c25'
plant='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base/'candidate-input.json')=='009deFC0D54AFE913C262D3FBBD6510816B100BA4E4D9AFBF23DA8203483F0BC'.lower()
manifest={r['path']:r['sha256'] for r in read(base/'candidate-input.json')['payloadFiles']}
manifest[plant]=sha(P(plant))
assert manifest[plant]==hashlib.sha256(subprocess.check_output(['git','show',parent+':'+plant])).hexdigest()
e=dict(source=parent,runtime=manifest[plant])
for v in [1,2,4,5]:
 human=v!=1
 run=d.name+('-r'+str(v) if human else '-ab-BronzePlayback-v1')
 out=project/'.codex-tmp'/(('statue-calibrated-hci-checks-' if human else 'hci-bronze-playback-')+run)
 src=d/run/'source-input.json'
 log=d.parent/('statue-calibrated-hci-20261123' if human else 'statue-effect-review-20261120')/run
 stats=read(log/'resources.json')
 ok=v in [1,5]
 assert stats['passed']==ok and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(src)
 expected=manifest.copy()
 if human:
  k='Assets/Editor/StatueCalibratedHciChecks.cs'
  expected[k]=sha(d/({2:'Statue',4:'Centered',5:'Park'}[v]+'.cs.txt'))
  expected[k+'.meta']=sha(d.parent/'statue-recast-20261220/test-meta.txt')
 else:expected['Assets/Editor/HciBronzePlaybackChecks.cs']=sha(d/'Playback.cs.txt')
 files=read(src)['payloadFiles']
 assert len(files)==len(expected) and {x['path']:x['sha256'] for x in files}==expected
 assert (out/'result.txt').read_text().startswith('PASS' if ok else 'FAIL: Shared hand recognition differed at Rule')
 e[run]=dict(passed=ok,minFreeGiB=min(x['freeRAMGiB'] for x in stats['samples']),hashes={p.name:sha(p) for p in [src,log/'unity.log',log/'resources.json',*out.glob('*.png')]})
 for name in ['result.txt','trace.txt' if human else 'timing.tsv']:shutil.copyfile(out/name,d/(str(v)+'-'+name))
 if not human:
  rows=[x.split() for x in (out/'timing.tsv').read_text().splitlines()]
  frames=[Image.open(out/('main-'+r[0]+'.png')).convert('RGB').crop((500,120,820,400)) for r in rows]
  ms=[round(1000*(float(b[1])-float(a[1]))) for a,b in zip(rows,rows[1:])]+[700]
  frames[0].save(d/'bronze.gif',save_all=True,append_images=frames[1:],duration=ms,loop=0,disposal=2)
 if v==5:
  sheet=Image.new('RGB',(900,245))
  for j,i in enumerate([0,1,4]):sheet.paste(Image.open(out/f'rise-{i}.png').resize((300,245)),(300*j,0))
  sheet.save(d/'rise.png')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert restored==read(base/'before.json') and len(restored)==1840
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')

