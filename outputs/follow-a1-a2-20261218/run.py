"""Run paired A1 x A2 offline ablations with Unity's Mono and engine math."""
import hashlib
import math
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'follow-p1-20261216'))
import bench

tmp = bench.scratch = bench.root / '.codex-tmp' / HERE.name
tmp.mkdir(parents=True, exist_ok=True)
source = bench.src / 'Stereo/TabletopVisualFollow.cs'
original = source.read_text(encoding='utf-8-sig')
# Disable only the exponential interpolation. Keep the motion-dependent deadband,
# confirmation, clock, prediction, and all local tracking eligibility checks.
direct = bench.replace_once(original,
    'Vector3 filtered = Vector3.Lerp(from, point, 1f - Mathf.Exp(-elapsed / tau));',
    'Vector3 filtered = point;')
(tmp/'Direct.cs').write_text(direct, encoding='utf8')
generator = (bench.old/'Replay.cs').read_text(encoding='utf-8-sig')
generator = generator[:generator.index('    static int comparedFrames;')] + '}\n'
generator = bench.replace_once(generator, 'class Replay', 'partial class Replay')
(tmp/'Generator.cs').write_text(generator, encoding='utf8')
rows, example = [], []
for cases, path in [('AC', source), ('BD', tmp/'Direct.cs')]:
    bench.compile_and_run(cases, [path, tmp/'Generator.cs', HERE/'Factorial.cs'],
                          bench.old/'send-ms.txt', cases+'.csv', cases+'-trace.csv', cases)
    rows.extend(bench.read(tmp/(cases+'.csv')))
    example.extend(bench.read(tmp/(cases+'-trace.csv')))

metrics = list(rows[0])[4:]
groups = defaultdict(dict)
for row in rows:
    key = (row['profile'], row['group'])
    pair = int(row['seed']), float(row['sigma_mm'])
    assert pair not in groups[key]
    groups[key][pair] = {m: float(row[m]) for m in metrics}
    assert all(math.isfinite(x) for x in groups[key][pair].values())
profiles = list(dict.fromkeys(r['profile'] for r in rows))
assert len(profiles) == 9 and len(rows) == 9*64*3*4
summary = []
effects = []
# Resample whole seed blocks, keeping all three noise levels and all variants
# together. Intervals reflect simulated timing/noise only.
rng = random.Random(1218)
resamples = [[rng.randrange(64) for _ in range(64)] for _ in range(2000)]
contrasts = {'B-A':(-1,1,0,0), 'C-A':(-1,0,1,0), 'D-A':(-1,0,0,1),
             'D-C-B+A':(1,-1,-1,1)}
for profile in profiles:
    branches = [groups[profile,g] for g in 'ABCD']
    keys = sorted(branches[0])
    assert len(keys) == 192 and all(sorted(x) == keys for x in branches)
    for k in keys:
        for field in ('frames','inputs'):
            assert len({x[k][field] for x in branches}) == 1
        for a, b in ((0,2),(1,3)):
            for field in ('accepted','age_ms','preview_frames'):
                assert branches[a][k][field] == branches[b][k][field]
    for noise in ['all', .6, 1.5, 3.]:
        use = [k for k in keys if noise == 'all' or k[1] == noise]
        for group, branch in zip('ABCD', branches):
            averages = {m:round(st.mean(branch[k][m] for k in use),6) for m in metrics}
            summary.append(dict(profile=profile, group=group, sigma_mm=noise, runs=len(use), **averages))
    for label, weights in contrasts.items():
        for m in ('lag_ms','jitter_mm','error_mm','step95_mm','ripple_mm_s','stop_mm','turn_mm','overshoot_mm'):
            by_seed = defaultdict(list)
            for k in keys:
                by_seed[k[0]].append(sum(w*b[k][m] for w,b in zip(weights,branches)))
            assert len(by_seed)==64 and all(len(v)==3 for v in by_seed.values())
            values = [st.mean(v) for v in by_seed.values()]
            delta = st.mean(values)
            bounds = sorted(sum(values[i] for i in sample)/64 for sample in resamples)
            effects.append(dict(profile=profile, contrast=label, metric=m, delta=round(delta,6),
                                lo95=round(bounds[49],6), hi95=round(bounds[1949],6)))

archive = {r['profile']:r for r in bench.read(HERE.parent/'follow-115-20261218/handoff.csv')
           if r['mode']=='final'}
for profile in ('fresh12','fresh20','fresh29'):
    a = next(r for r in summary if r['profile']==profile and r['group']=='A' and r['sigma_mm']=='all')
    for m in metrics:
        assert abs(a[m]-float(archive[profile][m])) < .00002, (profile,m,a[m],archive[profile][m])
for group, partner in [('A','C'),('B','D')]:
    first = [r for r in example if r['group']==group]
    second = [r for r in example if r['group']==partner]
    assert len(first)==len(second)>1000
    for a,b in zip(first, second):
        assert all(a[k]==b[k] for k in ('time_s','truth_mm','position_mm','target_mm','preview'))
        assert b['display_mm']==b['target_mm']
assert original == source.read_text(encoding='utf-8-sig')
bench.table(HERE/'runs.csv', rows)
bench.table(HERE/'summary.csv', summary)
bench.table(HERE/'effects.csv', effects)
bench.table(HERE/'example.csv', example)
print('PASS: paired traces, A2 isolation, 3 archived controls. Filter SHA256:',hashlib.sha256(source.read_bytes()).hexdigest())
print('profile group lag jitter error step95 stop turn accepted')
for r in summary:
    if r['sigma_mm']=='all':
        print(r['profile'],r['group'],*(round(r[m],3) for m in
              ('lag_ms','jitter_mm','error_mm','step95_mm','stop_mm','turn_mm','accepted')))
