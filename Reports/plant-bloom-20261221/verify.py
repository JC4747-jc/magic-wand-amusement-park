from pathlib import Path
import hashlib,json,subprocess,sys,shutil,itertools
from PIL import Image
d=Path(__file__).resolve().parent
root=d.parents[1]
project=Path("D:/MagicMRSourceCandidate/20261120")
base=d.parent/'android-fringe-20261221'
parent='7eee5133d941d01924f5751ff79928767214a7e0'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=root)
def mapping(p):
    rows=read(p)['payloadFiles']
    m={r['path']:r['sha256'].lower() for r in rows}
    assert len(m)==len(rows)==1858
    return m
subprocess.run([sys.executable,base/'verify_inputs.py','95d2e715'],check=True,stdout=subprocess.PIPE,cwd=root)
assert git('diff','--name-only','95d2e715',parent,'--','Assets','Packages','ProjectSettings').decode().strip()=='Assets/CaptureTo2D.cs'
before=read(base/'before.json')
assert len(before)==1840 and before=={p.relative_to(project).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (project/folder).rglob('*') if p.is_file()}
expected=mapping(base/'candidate-input.json')
capture='Assets/CaptureTo2D.cs'
expected[capture]=hashlib.sha256(git('show',parent+':'+capture)).hexdigest()
paths=['Assets/Scripts/MagicMR/ParkActor'+suffix+'.cs' for suffix in ('','.NaturalPlants')]
for p in paths:assert sha(d/(Path(p).name+'.txt'))==expected[p]
report=dict(parent=parent,source={p:sha(root/p) for p in paths},restored=len(before),runs={})
for tag in ['r1','r2','r4']:
    run=d.name+'-plantflow-'+tag
    source=d/run/'source-input.json'
    guard=d.parent/'plant-effect-review-20261120'/run/'resources.json'
    stats=read(guard)
    assert stats['passed'] and not stats['guardStop'] and stats['exitCode']==0 and stats['sourceMetadataSha256'].lower()==sha(source)
    if tag!='r1':expected.update(report['source'])
    expected['Assets/Editor/HciPlantFlowChecks.cs']=sha(d/('Rig.cs.txt' if tag=='r4' else 'Replay.cs.txt'))
    assert mapping(source)==expected
    out=project/'.codex-tmp'/('hci-plant-flow-'+run)
    assert (out/'result.txt').read_text().startswith('PASS ')
    angles=[r.split() for r in (out/'angles.tsv').read_text().splitlines()]
    fixed=[r for r in angles if not r[0].startswith('step')]
    motion=[r for r in angles if r not in fixed]
    frames=[r.split() for r in (out/'motion.tsv').read_text().splitlines()]
    geometry=(out/'geometry-samples.txt').read_text().splitlines()
    assert all('pot_stable=true' in row for row in geometry) and len(geometry)==len(frames)+8
    assert [r[0] for r in motion]==[r[0] for r in frames]
    assert {r[3] for r in frames}=={'10','11'} and len(frames)>=30
    assert len(fixed)==54 and {(n,int(t),int(y)) for n,t,y,*_ in fixed}==set(itertools.product(['B-dialogue','C-grown','C-seedling','grownOpen','smallOpen','grownClosed'],[0,35,65],[0,60,-60]))
    bloom=[r for r in fixed if r[0].endswith('Open')]
    def summary(group):
        gaps=[float(r[3]) for r in group]
        return dict(n=len(group),minGap=min(gaps),minEdge=min(float(r[4]) for r in group),overlap=sum(x<0 for x in gaps))
    if tag!='r1':
        assert summary(angles)['minGap']>4 and summary(angles)['minEdge']>5
    else:assert summary(bloom)['overlap']>0
    if tag=='r4':assert all(r[1:3]==['35','0'] for r in motion)
    for name in ('result.txt','angles.tsv','motion.tsv','geometry-samples.txt','grownOpen_0_0.png','grownOpen_35_0.png','smallOpen_65_-60.png'):
        shutil.copyfile(out/name,d/(tag+'-'+name))
    samples=[out/(r[0]+'_'+r[1]+'_'+r[2]+'.png') for r in motion]
    delays=[max(40,round(1000*(float(b[1])-float(a[1])))) for a,b in zip(frames,frames[1:])]+[400]
    if tag=='r4':
        images=[Image.open(p).crop((361,0,599,580)) for p in samples]
        images[0].save(d/'bloom.gif',save_all=True,append_images=images[1:],duration=delays,loop=0)
    report['runs'][tag]=dict(bloom=summary(bloom),motion=summary(motion),all=summary(angles),source=sha(source),guard=sha(guard),run=run,minRAMsampleGiB=min(x['freeRAMGiB'] for x in stats['samples']),frames={p.name:sha(p) for p in samples})
    print(tag,summary(motion),summary(angles),report['runs'][tag]['minRAMsampleGiB'])
(d/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')

