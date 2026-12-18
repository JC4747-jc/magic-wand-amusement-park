"""Check the exported replays and tabulate potential local matches, without simulating depth."""
from pathlib import Path
import csv
here=Path(__file__).resolve().parent
root=here.parents[1]
def read(name):
    with (here/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
probes=[]
for version in ['110','109']:
    old=[r for r in read('coverage') if r['recording']==version and r['cut']=='0.18']
    assert [int(r['proxy']) for r in old]==([446,848] if version=='110' else [642,910])
    details=read('local-details'+version)
    # This necessary condition approximates the extra budget. No right eye is
    # available to show whether early matches would pass the actual stereo gates.
    for label,mode,limit in [('baseline','empty',5),('extra','empty',8),('extra+distant','outside',8)]:
        rows=[r for r in details if r['radius']=='36' and r['profile']==mode and int(r['ms'])<=400]
        confirmed={r['seed'] for r in rows if int(r['rank'])<=5}
        candidates=[r for r in rows if r['seed'] in confirmed and int(r['rank'])<=limit]
        assert len(candidates)==len({r['frameId'] for r in candidates})
        probes.append(dict(recording=version,trial=label,found=len(candidates),
            blue=sum(int(r['proxy']) for r in candidates),distant=sum(1-int(r['rawEmpty']) for r in candidates),
            extra=sum(int(r['rank'])>5 for r in candidates)))
with (here/'policy.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=probes[0].keys())
    w.writeheader()
    w.writerows(probes)
for r in probes: print(*r.values())
n=0
for name in ['final','final-confirm','final-new','final-holdout']:
    data=read('prediction-'+name)
    for r in data:
        if r['ms']!='20':continue
        b=next(row for row in data if row['profile']==r['profile'] and row['ms']=='0')
        assert r['ok']=='True' and float(r['peakLead_mm'])<=2.001
        assert all(r[key]==b[key] for key in ('accepted','inputs','frames','preview_frames'))
        n+=int(r['runs'])
assert n==5220
scene=(root/'Assets/Scenes/BridgeStereoFusion.unity').read_text(encoding='utf8')
locator=(root/'Assets/Scripts/Perception/Stereo/StereoYoloLocator.cs').read_text(encoding='utf8')
assert 'predictionMs: 20' in scene and 'MaxDisplayLead = .002f' in locator
assert '1f - Mathf.InverseLerp(.10f, .125f, follow.SamplePeriod)' in locator
print('PASS',n,'paired traces')
