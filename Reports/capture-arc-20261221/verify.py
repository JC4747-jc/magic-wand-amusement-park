from pathlib import Path
import math,json,hashlib,base64,subprocess
d=Path(__file__).resolve().parent
root=d.parents[1]
project=Path("D:/MagicMRSourceCandidate/20261120")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def uri(p):return "data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode()
base=d.parent/'android-awake-20261221'
src='fc1e805c9c8b399363ea79596e7cdf6d7a20d929'
report=dict(source=src,runs={})
before=read(base/'before.json')
assert len(before)==1840 and before=={x.relative_to(project).as_posix():sha(x) for a in ['Assets','Packages','ProjectSettings'] for x in (project/a).rglob('*') if x.is_file()}
m=read(base/'candidate-input.json')
ui={'Assets/Editor/BridgeStereoBuild.cs','Assets/Scenes/BridgeStereoFusion.unity'}
assert set(subprocess.check_output(['git','diff','--name-only',m['gitHead'],src,'--','Assets','ProjectSettings','Packages']).decode().splitlines())==ui
probe='Assets/Editor/CaptureDemoTimelineChecks.cs'
prod={'Assets/CaptureTo2D.cs','Assets/Scenes/SampleScene.unity'}
traces=[]
for prefix in ('','sample-'):
 for tag in ('base2','arc'):
  new=tag=='arc'
  name=d.name+'-'+prefix.replace('-','')+'capturetimeline-'+tag
  out=project/'.codex-tmp'/(prefix+'capture-animation-timeline-'+name)
  log=d.parent/'scene-startup-review-20261120'/name
  stats=read(log/'resources.json')
  assert stats['passed'] and stats['exitCode']==0 and not stats['guardStop']
  assert (out/'result.txt').read_text().startswith('PASS: actual ')
  frozen=read(d/name/'source-input.json')['payloadFiles']
  assert len(frozen)==1858 and [x['path'] for x in frozen]==[x['path'] for x in m['payloadFiles']]
  changes={r['path']:r['sha256'] for r,b in zip(frozen,m['payloadFiles']) if r!=b}
  assert set(changes)==ui|{probe}|(prod if new else set())
  for k,h in changes.items():assert sha(d/'Replay.cs.txt' if k==probe else root/k)==h
  rows=[list(map(float,s.split())) for s in (out/'motion.tsv').read_text().splitlines()]
  assert len(rows)>30 and all(r[1:3]==[640,480] and r[5:7]==rows[0][5:7] for r in rows)
  end=rows[-1]
  err=math.dist(end[3:5],end[5:7])
  duration=end[0]-rows[0][0]
  assert 1.4<duration<1.7 and end[7]<.001
  dist=end[5]-320
  lift=max(y-240-(x-320)/dist*(end[6]-240) for t,w,h,x,y,*_ in rows)
  if new:
   assert err<.1 and min(end[-2:])>12 and lift>45 and max(r[8] for r in rows)>13.9
   assert rows[0][7]<.85 and max(r[7] for r in rows)>1 and end[8]<.1
  elif prefix:assert min(end[-2:])==-10
  else:assert 22<err<23
  samples=[min(rows,key=lambda r:abs(r[0]-rows[0][0]-i*duration/90)) for i in range(91)]
  traces.append(dict(card=uri(out/'captured-card.png'),bag=end[5:7],frames=[[round(r[i],4) for i in (3,4,7,8)] for r in samples]))
  report['runs'][name]=dict(frames=len(rows),duration=duration,endError=err,bottomRightMargins=end[-2:],maxLift=lift,minFreeGiB=min(r['freeRAMGiB'] for r in stats['samples']),changes=changes,result=(out/'result.txt').read_text(),hashes={p.name:sha(p) for p in [*out.glob('*.png'),out/'motion.tsv',log/'unity.log',log/'resources.json',d/name/'source-input.json']})
  print(name,len(rows),round(err,3),round(lift,2),end[-2:])
assert sha(root/'Assets/Backage_icon.png')==sha(root/'Assets/Resources/Backage_icon.png')
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
(d/'motion.js').write_text('const bagSrc='+json.dumps(uri(root/'Assets/Backage_icon.png'))+',runs='+json.dumps(traces,separators=(',',':'))+';\n')

(d/'preview.html').write_text((d/'player.html').read_text(encoding='utf8').replace('<script src="motion.js"></script>','<script>'+(d/'motion.js').read_text()+'</script>'),encoding='utf8')
