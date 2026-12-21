from pathlib import Path as P
import hashlib,json,subprocess,shutil
import numpy as np
from PIL import Image
d=P(__file__).resolve().parent
base=d.parent/'android-plant-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
parent='6647758194326dc6d3a9665ed3a61ed5e7cfed6a'
plant='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
beast='Assets/Scripts/MagicMR/FullBodyBronzeBeast.cs'
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base/'candidate-input.json')=='009deFC0D54AFE913C262D3FBBD6510816B100BA4E4D9AFBF23DA8203483F0BC'.lower()
manifest={r['path']:r['sha256'] for r in read(base/'candidate-input.json')['payloadFiles']}
manifest[plant]=sha(P(plant))
for path in [plant,beast]:
 assert manifest[path]==hashlib.sha256(subprocess.check_output(['git','show',parent+':'+path])).hexdigest()
e=dict(source=parent,old=manifest[beast],new=sha(P(beast)))
sheet=Image.new('RGB',(4*170,2*160))
for j,v in enumerate([1,3]):
 root=d if j else d.parent/'bronze-camera-20261221'
 run=root.name+'-ab-BronzePlayback-v'+str(v)
 out=project/'.codex-tmp'/('hci-bronze-playback-'+run)
 src=root/run/'source-input.json'
 log=d.parent/'statue-effect-review-20261120'/run
 stats=read(log/'resources.json')
 assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(src)
 expected=manifest.copy()
 if j:expected[beast]=e['new']
 expected['Assets/Editor/HciBronzePlaybackChecks.cs']=sha(root/'Playback.cs.txt')
 files=read(src)['payloadFiles']
 assert len(files)==len(expected) and {x['path']:x['sha256'] for x in files}==expected
 assert (out/'result.txt').read_text().startswith('PASS')
 proof=e[run]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in stats['samples']),hashes={p.name:sha(p) for p in [src,log/'unity.log',log/'resources.json',*out.glob('*.png')]})
 for name in ['result.txt','timing.tsv']:shutil.copyfile(out/name,d/(str(v)+'-'+name))
 rows=[x.split() for x in (out/'timing.tsv').read_text().splitlines() if not x.startswith('metal')]
 assert len(rows)==13 and rows[-1][0]=='return'
 frames=[Image.open(out/('main-'+r[0]+'.png')).convert('RGB').crop((568,192,738,352)) for r in rows]
 proof['meanChestY']=[]
 for i,k in enumerate([0,3,5,12]):
  sheet.paste(frames[k],(170*i,160*j))
  proof['meanChestY'].append(round(float(np.array(frames[k].convert('L'))[79:109,67:106].mean()),2))
 if j:
  shutil.copyfile(out/'main-metal.png',d/'metal.png')
  ms=[round(1000*(float(b[1])-float(a[1]))) for a,b in zip(rows,rows[1:])]+[700]
  frames[0].save(d/'stretch.gif',save_all=True,append_images=frames[1:],duration=ms,loop=0,disposal=2)
sheet.save(d/'comparison.png')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert restored==read(base/'before.json') and len(restored)==1840
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')

