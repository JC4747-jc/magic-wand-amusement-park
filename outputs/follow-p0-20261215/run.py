"""Run from the project checkout with Python 3 and Unity's bundled Mono + Roslyn."""
from pathlib import Path
import csv
import hashlib
import os
import random
import statistics as st
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[1]
scratch = root / '.codex-tmp/follow-p0-20261215'
scratch.mkdir(parents=True, exist_ok=True)
data = Path(os.environ.get('UNITY_EDITOR_DATA', 'D:/Unity/Editor/Data'))
mono = data / 'MonoBleedingEdge'
engine = data / 'Managed/UnityEngine'
source = root / 'Assets/Scripts/Perception/Stereo/TabletopVisualFollow.cs'
raw = source.read_bytes()
print('Production SHA256', hashlib.sha256(raw).hexdigest(), flush=True)
trial = raw.decode('utf-8-sig')
for old, new in [
    ('public sealed class TabletopVisualFollow\n    {',
     'public sealed class TrialFollow\n    {\n        public float A0,A1,B0,B1;'),
    ('Mathf.Lerp(.085f, .010f, motion)', 'Mathf.Lerp(A0, A1, motion)'),
    ('Mathf.Lerp(.042f, .023f, motion)', 'Mathf.Lerp(B0, B1, motion)'),
]:
    trial = trial.replace('\r\n', '\n')
    assert trial.count(old) == 1, 'Unexpected production filter: ' + old
    trial = trial.replace(old, new)
(scratch / 'Trial.cs').write_text(trial, encoding='utf8')

default = (85, 10, 42, 23)
cases = {'base': default}
for i, (label, values) in enumerate([
    ('alphaSlow', (55, 65, 75, 95, 105, 125)), ('alphaFast', (4, 6, 8, 12, 16, 22)),
    ('betaSlow', (27, 32, 37, 47, 52, 57)), ('betaFast', (13, 16, 19, 21, 25, 28, 33)),
]):
    for v in values:
        cases[label+str(v)] = default[:i] + (v,) + default[i+1:]
controls = {k:'base' for k in cases}
# Refine beta while holding alpha fixed, including an independent base-alpha control.
for a in (85,75):
    control = 'base' if a==85 else 'alphaSlow75'
    for b in (35,36,37,38,39,40,41):
        if b==37 and a==85:
            continue
        k=f'a{a}b{b}'
        cases[k] = (a,10,b,23)
        controls[k] = control
    k = f'a{a}fast22'
    cases[k] = (a,10,42,22)
    controls[k] = control
assert all(sum(x!=y for x,y in zip(cases[k],cases[c]))==1 for k,c in controls.items() if k!='base')
(scratch / 'cases.txt').write_text(''.join(k+','+','.join(map(str,v))+'\n' for k,v in cases.items()))
times = here / 'send-ms.txt'
if not times.exists():
    packets = sorted((root / '.codex-tmp/ab110-20261214-224706').glob('*.jpg'))
    stamps = [int(p.stem.split('_')[-1]) for p in packets]
    assert len(stamps)==1969 and stamps==sorted(stamps)
    times.write_text(''.join(str(t-stamps[0])+'\n' for t in stamps))
seconds = [int(s)*.001 for s in times.read_text().splitlines()]
assert len(seconds)==1969 and abs(seconds[-1]-46.288)<.00001
(scratch / 'send.txt').write_text(''.join(f'{t:.3f}\n' for t in seconds))
exe = scratch / 'Replay.exe'
env = dict(os.environ, MONO_PATH=str(engine))
def invoke(*args):
    subprocess.run([mono/'bin/mono.exe', *args], check=True, cwd=scratch, env=env)
invoke(mono/'lib/mono/4.5/csc.exe', '/nologo', '/optimize+', '/langversion:latest',
       '/reference:'+str(mono/'lib/mono/4.5/Facades/netstandard.dll'),
       '/reference:'+str(engine/'UnityEngine.CoreModule.dll'), '/out:'+str(exe),
       source, scratch/'Trial.cs', here/'Replay.cs')
invoke(exe, 'cases.txt', 'send.txt', 'trials.csv')
assert source.read_bytes()==raw
with (scratch/'trials.csv').open() as f:
    records=list(csv.DictReader(f))
assert len(records)==612*len(cases)
metrics = list(records[0])[4:]
groups = {}
for r in records:
    key = r['profile'],r['case']
    groups.setdefault(key, []).append({k:float(r[k]) for k in metrics})
summary = {k:{m:st.mean(v[m] for v in vals) for m in metrics} for k,vals in groups.items()}
def allowed(v,b):
    return (all(v[m]<=1.05*b[m] for m in ('jitter_mm','ripple_mm_s','step95_mm')) and
            all(v[m]<=b[m]+.5 for m in ('stop_mm','turn_mm','error_mm')) and
            v['accepted']>=.995*b['accepted'])
with (here/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['profile','case','control','alphaSlowMs','alphaFastMs','betaSlowMs','betaFastMs',
                'runs','withinLimits','gain_ms',*metrics])
    for (profile,key),v in summary.items():
        b=summary[profile,'base']
        w.writerow([profile,key,controls[key],*cases[key],len(groups[profile,key]),allowed(v,b),
                    round(b['lag_ms']-v['lag_ms'],5),*(round(v[m],5) for m in metrics)])
        if profile=='primary':
            print(f"{key:15} {allowed(v,b)!s:5} gain={b['lag_ms']-v['lag_ms']:+6.2f} ms "
                  f"jitter={v['jitter_mm']:.3f} ripple={v['ripple_mm_s']:.2f} step95={v['step95_mm']:.2f}")
print('PASS',len(records),'paired case runs')

# Check every comparison has the same observations and display clock. Beta must not
# change any acceptance decisions. Treat the three noise settings per seed as a block.
keys = ('profile','seed','sigma_mm','frames','inputs')
base = [tuple(r[k] for k in keys) for r in records if r['case']=='base']
assert len(set(base)) == 612
for case,control in controls.items():
    assert [tuple(r[k] for k in keys) for r in records if r['case']==case] == base
    if cases[case][:2] == cases[control][:2]:
        for profile,c in groups:
            if c!=case: continue
            for row,ref in zip(groups[profile,case],groups[profile,control]):
                assert all(row[m]==ref[m] for m in ('accepted','age_ms','preview_frames'))
print('PASS identical input counts, clock and beta-only acceptance decisions')
comparisons = [('base','alphaSlow75'), ('base','a85b35'), ('alphaSlow75','a75b35'),
               ('a85b35','a75b35'), ('base','a75b35'), ('base','a75b39'), ('base','a75b40')]
with (here/'paired.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['profile','from','to','seed_blocks','gain_ms','low95_ms','high95_ms',
                'jitter_change_pct','speed_ripple_change_pct','step95_change_pct'])
    for profile in ('primary','verify','verifyNoPreview'):
        for k,c in comparisons:
            gains=[a['lag_ms']-b['lag_ms'] for a,b in zip(groups[profile,k],groups[profile,c])]
            chunks=[st.mean(gains[i:i+3]) for i in range(0,len(gains),3)]
            rng=random.Random(12015)
            reps=sorted(sum(rng.choices(chunks,k=len(chunks)))/len(chunks) for _ in range(5000))
            pct=[100*(summary[profile,c][m]/summary[profile,k][m]-1)
                 for m in ('jitter_mm','ripple_mm_s','step95_mm')]
            w.writerow([profile,k,c,len(chunks),*[round(x,5) for x in
                (st.mean(gains),reps[124],reps[4874],*pct)]])
profiles = list(dict.fromkeys(p for p,k in summary))
qualified = [c for c in cases if all(allowed(summary[p,c],summary[p,'base']) for p in profiles)]
winner = min(qualified, key=lambda c:summary['primary',c]['lag_ms'])
print('Qualified on all profile averages:', len(qualified), 'of', len(cases),
      'lowest primary lag:', winner, cases[winner])
