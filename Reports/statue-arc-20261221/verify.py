from pathlib import Path as P
import hashlib,json,subprocess,shutil
import numpy as np
from PIL import Image
d=P(__file__).resolve().parent
base=d.parent/'android-plant-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
parent='f2fa68827f830a0af50ca99e11452e6328f195e5'
plant='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base/'candidate-input.json')=='009deFC0D54AFE913C262D3FBBD6510816B100BA4E4D9AFBF23DA8203483F0BC'.lower()
manifest={r['path']:r['sha256'] for r in read(base/'candidate-input.json')['payloadFiles']}
assert manifest[plant]==hashlib.sha256(subprocess.check_output(['git','show',parent+':'+plant])).hexdigest()
e=dict(source=parent,runtime=sha(P(plant)))
sheet=Image.new('RGB',(5*148,2*172))
for v in [1,2,3]:
 live=v==3
 run=d.name+'-ab-'+('StatuePlayback' if live else 'BridgeRoutes')+'-v'+str(v)
 src=d/run/'source-input.json'
 out=project/'.codex-tmp'/(('hci-statue-playback-' if live else 'park-bridge-route-checks-')+run)
 log=d.parent/('statue-effect-review-20261120' if live else 'park-bridge-routes-20261122')/run
 stats=read(log/'resources.json')
 assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(src)
 expected=manifest.copy()
 if v>1:expected[plant]=e['runtime']
 if live:expected['Assets/Editor/HciStatuePlaybackChecks.cs']=sha(d/'Playback.cs.txt')
 else:
  for ext,n in [('', 'cs'),('.meta','meta')]:expected['Assets/Editor/ParkBridgeRouteChecks.cs'+ext]=sha(d/('ab.'+n+'.txt'))
 files=read(src)['payloadFiles']
 assert len(files)==len(expected) and {x['path']:x['sha256'] for x in files}==expected
 assert (out/'result.txt').read_text().startswith('PASS')
 proof=e[str(v)]=dict(minFreeGiB=min(x['freeRAMGiB'] for x in stats['samples']),hashes={p.name:sha(p) for p in [src,log/'unity.log',log/'resources.json',*out.glob('*.png')]})
 for f in out.iterdir():
  if f.suffix in ('.txt','.csv','.tsv'):shutil.copyfile(f,d/(str(v)+'-'+f.name))
 if live:
  assert (out/'lights.tsv').read_text().splitlines()==[str(i)+'\t2\tcleared' for i in (6,7,9,11,13,14)]
  continue
 data=np.loadtxt(out/'motion.tsv')
 assert len(data)>=48 and data[0,2]==0 and data[-1,2]==1 and np.all(np.diff(data[:,2])>=0)
 assert np.allclose(data[0,3:7],data[-1,3:7],atol=.0001) and data[-1,7]==0
 assert np.min(np.ptp(data[:,[4,6]],axis=0))*432>50
 frames=[Image.open(out/f'pose-{i}.png').convert('RGB').crop((448,122,596,294)) for i in range(len(data))]
 for j,t in enumerate([0,.215,.48,.83,1]):
  sheet.paste(frames[np.argmin(abs(data[:,2]-t))],(148*j,172*(v-1)))
 def amber(frame):
  r,g,b=np.asarray(frame).astype(int).transpose(2,0,1)
  return int(((r>80)&(g<r*.8)&(b<g*.7)&(g>20)).sum())
 counts=[amber(f) for f in frames]
 proof.update(peak=max(counts),samples=len(data),active=int(sum(data[:,7]==2)),pixels=counts)
 print(v,max(counts),proof['active'],counts[-1])
 if v==2:
  assert max(counts)>e['1']['peak'] and proof['active']>10 and counts[-1]==0
  ms=[max(10,round(100*x)*10) for x in np.diff(data[:,1])]+[400]
  frames[0].save(d/'stretch.gif',save_all=True,append_images=frames[1:],duration=ms,loop=0,disposal=2)
sheet.save(d/'comparison.png')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert restored==read(base/'before.json') and len(restored)==1840
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')

