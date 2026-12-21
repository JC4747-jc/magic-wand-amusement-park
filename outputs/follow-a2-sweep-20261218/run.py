"""Paired display-time-constant sweep. Run from the repository with Python -B."""
import hashlib
import math
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / 'follow-a1-a2-20261218'
sys.path.insert(0, str(here.parent/'follow-p1-20261216'))
import bench

tmp = bench.scratch = bench.root/'.codex-tmp'/here.name
tmp.mkdir(parents=True, exist_ok=True)
source = bench.src/'Stereo/TabletopVisualFollow.cs'
digest = hashlib.sha256(source.read_bytes()).hexdigest()
generator = (bench.old/'Replay.cs').read_text(encoding='utf-8-sig')
generator = generator[:generator.index('    static int comparedFrames;')] + '}\n'
generator = bench.replace_once(generator, 'class Replay', 'partial class Replay')
(tmp/'Generator.cs').write_text(generator, encoding='utf8')

# Reuse exactly the same prevalidated inputs, handoff model, and scoring windows.
code = (prior/'Factorial.cs').read_text(encoding='utf8')
for before, after in [
    ('bool smooth = group == "A" || group == "B";', 'float scale = int.Parse(group) / 100f;'),
    ('smooth ? TabletopVisualFollow.RenderStep(old, target, frame.dt, tau) : target',
     'TabletopVisualFollow.RenderStep(old, target, frame.dt, tau * scale)'),
    ('foreach (char group in args[3])', "foreach (string group in args[3].Split(','))"),
    ('Generate(name, seed+i,', 'Generate(name, int.Parse(args[4])+seed+i,')
]:
    code = bench.replace_once(code, before, after)
coarse = [100,80,60,40,20,0]
fine = [90,94,95,96,97,98,99]
controls = {(r['profile'], r['seed'], r['sigma_mm'], {'A':100,'C':0}[r['group']]):r
            for r in bench.read(prior/'runs.csv') if r['group'] in ('A','C')}
assert len(controls) == 3456
relative = ('jitter_mm','ripple_mm_s','step95_mm')
absolute = ('error_mm','stop_mm','turn_mm','overshoot_mm','overshoot95_mm')

def run(label, levels, offset, stages=False):
    program = code
    if stages:
        program = bench.replace_once(program, 'float scale = int.Parse(group) / 100f;', '')
        program = bench.replace_once(program, 'display = TabletopVisualFollow.RenderStep(',
            '''string stage = showing ? "preview" : tau == .065f ? "return" : "normal";
            float scale = group == stage ? .8f : 1f;
            display = TabletopVisualFollow.RenderStep(''')
    levels = [str(v) for v in levels]
    cs = tmp/(label+'.cs')
    cs.write_text(program, encoding='utf8')
    bench.compile_and_run(label, [source,tmp/'Generator.cs',cs],
                          bench.old/'send-ms.txt', label+'.csv', label+'-trace.csv',
                          ','.join(map(str,levels)), str(offset))
    rows = bench.read(tmp/(label+'.csv'))
    assert len(rows)==9*192*len(levels)
    fields = list(rows[0])[4:]
    pairs = defaultdict(dict)
    for r in rows:
        key = r['profile'],r['seed'],r['sigma_mm']
        level = r['group']
        assert level not in pairs[key]
        pairs[key][level] = {k:float(r[k]) for k in fields}
        assert all(math.isfinite(v) for v in pairs[key][level].values())
        if not offset and level in ('100','0'):
            ref = controls[(*key,int(level))]
            assert all(float(ref[k])==float(r[k]) for k in fields), (key,level)
    profiles = list(dict.fromkeys(k[0] for k in pairs))
    assert len(profiles)==9
    for variants in pairs.values():
        assert sorted(variants)==sorted(levels)
        for k in ('inputs','accepted','frames','age_ms','preview_frames'):
            assert len({v[k] for v in variants.values()})==1
    traces = defaultdict(list)
    for row in bench.read(tmp/(label+'-trace.csv')):
        traces[row['group']].append(row)
    for level in levels:
        assert len(traces[level])==len(traces['100'])>1000
        for a,b in zip(traces['100'],traces[level]):
            assert all(a[k]==b[k] for k in ('time_s','truth_mm','position_mm','target_mm','preview'))
            if level=='0':
                assert b['display_mm']==b['target_mm']
    summary = []
    for p in profiles:
        for noise in ('all','0.6','1.5','3'):
            subset = [v for (profile,seed,sigma),v in pairs.items()
                      if p==profile and noise in ('all',sigma)]
            assert len(subset)==(192 if noise=='all' else 64)
            for level in levels:
                metrics = {k:st.fmean(v[level][k] for v in subset) for k in fields}
                metrics['overshoot95_mm'] = sorted(v[level]['overshoot_mm'] for v in subset)[math.ceil(.95*len(subset))-1]
                if level=='100':
                    base = metrics
                changes = {k+'_pct':100*(metrics[k]/base[k]-1) for k in relative}
                changes.update({k+'_delta':metrics[k]-base[k] for k in absolute})
                limits = [k for k,v in changes.items() if v>(5 if k.endswith('_pct') else
                          1 if k=='overshoot95_mm_delta' else .5)]
                summary.append(dict(profile=p,sigma_mm=noise,tau_pct=level,n=len(subset),
                                gain_ms=base['lag_ms']-metrics['lag_ms'],**metrics,**changes,
                                passed=not limits,exceeded='|'.join(limits)))
    scores = []
    for level in levels:
        tests = [r for r in summary if r['tau_pct']==level]
        main = tests[0]
        assert main['profile']=='fresh12' and main['sigma_mm']=='all'
        score = dict(tau_pct=level,passed=sum(r['passed'] for r in tests),total=len(tests),
                     **{k:main[k] for k in ('lag_ms','gain_ms','error_mm','jitter_mm','step95_mm','ripple_mm_s','stop_mm','turn_mm')},
                     **{'worst_'+k+'_pct':max(r[k+'_pct'] for r in tests) for k in relative})
        scores.append(score)
        print(label,level, *[round(v,4) for v in list(score.values())[1:]],flush=True)
    if stages:
        for r in summary+scores:
            r['scaled_stage'] = r.pop('tau_pct').replace('100','baseline')
    bench.table(here/(label+'-runs.csv'),rows)
    bench.table(here/(label+'-summary.csv'),summary)
    bench.table(here/(label+'-scores.csv'),scores)
    return scores,pairs

if '--stages' in sys.argv:
    run('stages',[100,'normal','preview','return'],0,stages=True)
    sys.exit(0)

scores, train = run('sweep',coarse+fine,0)
# Minimize primary lag among scales passing all profiles and noise strata.
best = min((s for s in scores if s['passed']==s['total']),key=lambda s:s['lag_ms'])['tau_pct']
print('Selected',best,flush=True)
if best!='100':
    validation, test = run('holdout',[100,best],1000000)
    assert not ({k[1] for k in train} & {k[1] for k in test})
    rng = random.Random(20261218)
    intervals = []
    for profile in dict.fromkeys(k[0] for k in test):
        for field in ('lag_ms','jitter_mm','step95_mm','ripple_mm_s','error_mm','stop_mm'):
            blocks=defaultdict(list)
            for (p,seed,noise),pair in test.items():
                if p==profile:
                    blocks[seed].append(pair[best][field]-pair['100'][field])
            assert len(blocks)==64 and all(len(v)==3 for v in blocks.values())
            deltas=[st.fmean(v) for v in blocks.values()]
            bs=sorted(st.fmean(rng.choices(deltas,k=64)) for _ in range(2000))
            intervals.append(dict(profile=profile,tau_pct=best,metric=field,delta=st.fmean(deltas),
                                  lo95=bs[49],hi95=bs[1949]))
    bench.table(here/'holdout-intervals.csv',intervals)
assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
print('PASS: both endpoints match archived trials, paired inputs and example targets verified.',digest)
