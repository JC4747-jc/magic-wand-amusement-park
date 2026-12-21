"""Audit both guarded local runs and collect lossless rendered samples."""
from pathlib import Path
from hashlib import sha256
import math, json, re, subprocess, sys
from PIL import Image, ImageChops

d=Path(__file__).resolve().parent
base=d.parent/'android-fringe-20261221'
rev='95d2e715da2e5a0e795caa04b49787df544a18f3'
fixture=Path('D:/MagicMRSourceCandidate/20261120')
def sha(p): return sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_bytes())
def mapping(p):
    rows=read(p)['payloadFiles']
    result={r['path']:r['sha256'].lower() for r in rows}
    assert len(result)==len(rows)==1858
    return result

subprocess.run([sys.executable,base/'verify_inputs.py',rev],check=True)
before=read(base/'before.json')
now={p.relative_to(fixture).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (fixture/folder).rglob('*') if p.is_file()}
assert len(now)==1840 and now==before
apk=read(base/'acceptance.json')
plan=(d.parents[1]/'BRANCH_SCENE_PLAN.md').read_text(encoding='utf-8')
rows=re.findall(r'^\| (\w+) \|',plan[plan.index('| ParkTree | 树模型'):],re.M)[:14]
assert len(set(rows))==14 and sorted(rows+['ForestBlockout'])==sorted(Path(s).stem for s in apk['scenes'])
report=dict(parent=rev,apk=apk['sha256'],planScenes=rows,extra='ForestBlockout',restored=len(now),runs={})
expected=mapping(base/'candidate-input.json')
expected['Assets/Editor/CaptureDemoTimelineChecks.cs']=sha(d/'Replay.cs.txt')
capture='Assets/CaptureTo2D.cs'
assert expected[capture]==sha(d/'baseline.cs.txt')
for version in ['r1','r2']:
  if version=='r2':
    expected[capture]=sha(d.parents[1]/capture)
    report['newSource']=expected[capture]
  for name,prefix in [('DesktopCaptureDemo',''),('SampleScene','sample')]:
    rid=d.name+'-'+prefix+'capturetimeline-'+version
    raw=fixture/'.codex-tmp'/('sample-'*bool(prefix)+'capture-animation-timeline-'+rid)
    source=d/rid/'source-input.json'
    guard=d.parent/'scene-startup-review-20261120'/rid/'resources.json'
    r=read(guard)
    assert mapping(source)==expected and r['passed'] and not r['guardStop'] and r['exitCode']==0
    assert r['sourceMetadataSha256'].lower()==sha(source)
    assert (raw/'result.txt').read_text().startswith('PASS: actual '+name+' bindings,')
    name=name+'-'+version
    motion=[list(map(float,line.split())) for line in (raw/'motion.tsv').read_text().splitlines()]
    end=motion[-1]
    duration=end[0]-motion[0][0]
    assert len(motion)>30 and all(row[1:3]==[640,480] and row[5:7]==end[5:7] for row in motion)
    assert math.dist(end[3:5],end[5:7])<.1 and end[7]<.001 and end[8]<.1 and 1.4<duration<1.7
    lift=max(y-240-(x-320)/(end[5]-320)*(end[6]-240) for t,w,h,x,y,*_ in motion)
    assert lift>45 and max(row[8] for row in motion)>13.9
    out=d/name
    out.mkdir(exist_ok=True)
    files={}
    for p in [*sorted(raw.glob('canvas-*.png')),raw/'result.txt',raw/'reset-source.txt',raw/'captured-card.png']:
        (out/p.name).write_bytes(p.read_bytes())
        files[p.name]=sha(p)
    frames=[Image.open(out/f'canvas-{i}.png').convert('RGB') for i in range(7)]
    assert len(set(files[f'canvas-{i}.png'] for i in range(5)))==5
    assert ImageChops.difference(frames[5],frames[6]).getbbox() is None
    boxes=[ImageChops.difference(f,frames[5]).getbbox() for f in frames[:5]]
    assert all(0<x<X<640 and 0<y<Y<480 for x,y,X,Y in boxes)
    assert boxes[-1][0]>boxes[0][2] and boxes[-1][1]>boxes[0][3]
    report['runs'][name]=dict(run=rid,secondsVisible=duration,lift=lift,files=files,boxes=boxes,guard=sha(guard),input=sha(source),
        motion=sha(raw/'motion.tsv'),seconds=r['seconds'],minSampleGiB=min(a['freeRAMGiB'] for a in r['samples']))
    print(name,boxes,report['runs'][name]['minSampleGiB'])
  if version=='r2':
    for scene in ('DesktopCaptureDemo','SampleScene'):
        pair=[]
        for tag in ('r1','r2'):
            x,y,X,Y=report['runs'][scene+'-'+tag]['boxes'][-1]
            pair.append(X-x)
        assert pair[1]>=2*pair[0]
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')

