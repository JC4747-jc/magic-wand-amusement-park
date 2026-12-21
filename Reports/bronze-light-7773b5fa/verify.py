from pathlib import Path as P
import json,hashlib,datetime,shutil,subprocess
from PIL import Image
import numpy as np
d=P('Reports/bronze-light-7773b5fa')
old=d.parent/'bronze-lj-20261222'
project=P('D:/MagicMRSourceCandidate/20261120')
base=d.parent/'android-scroll-20261222'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
k='Assets/Scripts/MagicMR/FullBodyBronzeBeast.Geometry.cs'
rev='25cb4446c51b2f439359f00c8245fbb7bea70a4c'
assert sha(old/'comparison.json')=='284db00c52f16d87208b2830c9b6ab79b674724d1d3f0e524cb3c9f23b94bb5d'
assert sha(base/'candidate-input.json')=='ab5cce6c6f376f2d6617919f8866ff0535284bb65e095e4bf1b627f12084c52e'
def get(p):return {i['path']:i['sha256'] for i in read(p)['payloadFiles']}
start=get(base/'candidate-input.json')
assert len(start)==1860 and start[k]==hashlib.sha256(subprocess.check_output(['git','show',rev+':'+k])).hexdigest()
new=sha(d/'Geometry.cs.txt' if (d/'Geometry.cs.txt').exists() else P(k))
assert new!=start[k]
runs={}
for bridge,v in [(False,1),(False,2),(True,2)]:
    check,group,folder=('BridgeRoutes','park-bridge-routes-20261122','park-bridge-route-checks') if bridge else ('BronzePlayback','statue-effect-review-20261120','hci-bronze-playback')
    run=f'{d.name}-{check}-v{v}'
    lab=d/run/'source-input.json'
    stats=read(d.parent/group/run/'resources.json')
    assert stats['passed'] and not stats['guardStop'] and stats['exitCode']==0 and stats['sourceMetadataSha256'].lower()==sha(lab)
    path=project/'.codex-tmp'/(folder+'-'+run)
    manifest=get(lab)
    if bridge:
        prior=old/(old.name+'-BridgeRoutes-v2')/'source-input.json'
        assert sha(prior)==read(old/'comparison.json')['source']
        expected=get(prior)
        assert len(expected)==1864 and set(i for i in start if start[i]!=expected[i])=={'Assets/MagicMR/Park/ParkStatue.prefab'}
        events=(path/'voice.tsv').read_text().splitlines()
        assert len(events)==5 and events[-1]=='pause\tstopped'
        for j,line in enumerate(events[:4]):
            page,time,playing,samples=line.split('\t')
            assert int(page)==j+1 and 1.5+4*j<=float(time)<2+4*j and playing=='True' and samples=='352800'
        files=['Scroll-%d.png'%n for n in range(1,5)]+['casts.tsv','voice.tsv','states.tsv','result.txt']
        assert len((path/'casts.tsv').read_text().splitlines())==4
    else:
        expected=start.copy()
        files=sorted(p.name for p in path.glob('*.png'))+['result.txt']
        assert len(files)>=7
    if v==2:expected[k]=new
    assert expected==manifest and len(read(lab)['payloadFiles'])==len(expected)
    runs[run]=dict(source=sha(lab),hashes={n:sha(path/n) for n in files},result=(path/'result.txt').read_text().strip(),minFreeGiB=min(a['freeRAMGiB'] for a in stats['samples']))
    if bridge:
        shutil.copyfile(path/'Scroll-2.png',d/'scroll.png')
    else:
        shutil.copyfile(path/'00-idle.png',d/f'idle-{v}.png')
        if v==2:shutil.copyfile(path/'02-live-stretch.png',d/'stretch.png')
before=read(base/'before.json')
assert len(before)==1840 and before=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
def rgb(p):return np.array(Image.open(p).convert('RGB')).astype(float)
a,b=[rgb(d/f'idle-{v}.png') for v in (1,2)]
mask=(a!=b).any(axis=2)
def measure(a,b,mask):
    vals=[im[mask]@[.2126,.7152,.0722] for im in (a,b)]
    assert vals[0].size and np.median(vals[1])>np.median(vals[0])
    return dict(changed=int(mask.sum()),medians=[round(float(np.median(x)),2) for x in vals])
idle=measure(a,b,mask)
a,b=rgb(old/'Scroll-2.png'),rgb(d/'scroll.png')
assert np.array_equal(a[:200,390:660],b[:200,390:660])
a,b=a[210:278,485:560],b[210:278,485:560]
scroll=measure(a,b,(a!=b).any(axis=2))
(d/'evidence.json').write_text(json.dumps(dict(source=rev,verified=datetime.datetime.now().astimezone().isoformat(),prior=start[k],candidate=new,runs=runs,idle=idle,scroll=scroll),indent=2),newline="\n")
print(idle,scroll)
