"""Vary a normalization endpoint, deadband endpoint or timing weight in isolation."""
import hashlib
import random
import statistics as st
import math
from bench import here,src,scratch,old,compile_and_run,replace_once,read,table

source=src/'Stereo/TabletopVisualFollow.cs'
digest=hashlib.sha256(source.read_bytes()).hexdigest()
assert digest=='aa1cbee782b8a3f228eeccb5ac7bf82e7e34ba687f588a2e9e99962b6f213cec'
# Reuse P0's four input columns and unit conversion, without changing its files.
# A0/A1 now hold speed limits in m/s. B0/B1 hold deadbands in m.
trial=source.read_text(encoding='utf-8-sig')
for a,b in [
    ('public sealed class TabletopVisualFollow\n    {',
     'public sealed class TrialFollow\n    {\n        public float A0,A1,B0,B1,PeriodWeight;'),
    ('SamplePeriod * 1.8f)), .25f);','SamplePeriod * 1.8f)), PeriodWeight);'),
    ('Mathf.InverseLerp(.025f, .26f, velocity.magnitude)','Mathf.InverseLerp(A0, A1, velocity.magnitude)'),
    ('Mathf.Lerp(.002f, .0005f, motion)','Mathf.Lerp(B0, B1, motion)')]:
    trial=replace_once(trial,a,b)
assert 'Mathf.Lerp(.085f, .010f, motion)' in trial and 'Mathf.Lerp(.042f, .023f, motion)' in trial
(scratch/'Trial.cs').write_text(trial,encoding='utf8')
fields=['speedLow_mm_s','speedHigh_mm_s','deadSlow_mm','deadFast_mm','periodWeight']
base=(25,260,2,.5,.25)
cases={'base':base}
for i,(label,vals) in enumerate([
    ('low',[0,10,15,20,30,35,40,50,60]),('high',[160,180,200,220,230,240,250,270,280,300,320,360]),
    ('still',[.5,.75,1,1.25,1.5,1.75,2.25,2.5,3,3.5,4]),('moving',[0,.1,.25,.4,.6,.75,1,1.25,1.5]),
    ('period',[.05,.1,.15,.20,.30,.35,.40,.50,.65,.8,1])]):
    for value in vals:
        cases[label+str(value)]=base[:i]+(value,)+base[i+1:]
assert all(sum(x!=y for x,y in zip(base,v))==1 for k,v in cases.items() if k!='base')
(scratch/'cases.txt').write_text(''.join(k+','+','.join(map(str,v))+'\n' for k,v in cases.items()))
(scratch/'send.txt').write_text(''.join(f'{int(t)*.001:.3f}\n' for t in (old/'send-ms.txt').read_text().splitlines()))
common=[source,scratch/'Trial.cs']
replay=replace_once((old/'Replay.cs').read_text(encoding='utf-8-sig'),
    'B1=float.Parse(line[4])/1000f};','B1=float.Parse(line[4])/1000f, PeriodWeight=float.Parse(line[5])};')
(scratch/'Replay.cs').write_text(replay,encoding='utf8')
compile_and_run('Motion',common+[scratch/'Replay.cs'],'cases.txt','send.txt','motion_raw.csv')
compile_and_run('Small',common+[here/'Small.cs'],'cases.txt',here/'small.csv')
compile_and_run('Period',common+[here/'Period.cs'],'cases.txt',here/'period.csv')
assert hashlib.sha256(source.read_bytes()).hexdigest()==digest

rows=read(scratch/'motion_raw.csv')
assert len(rows)==612*len(cases)
metrics=list(rows[0])[4:]
groups={}
for r in rows:
    key=(r['profile'],r['case'])
    groups.setdefault(key,{})[(int(r['seed']),float(r['sigma_mm']))]={k:float(r[k]) for k in metrics}
for (p,c),items in groups.items():
    assert len(items)==len(groups[p,'base'])
    for sid,x in items.items():
        b=groups[p,'base'][sid]
        assert all(x[k]==b[k] for k in ['frames','inputs']) and all(math.isfinite(v) for v in x.values())
avg={(p,c):{m:st.mean(x[m] for x in items.values()) for m in metrics} for (p,c),items in groups.items()}
oldbase={r['profile']:r for r in read(old/'summary.csv') if r['case']=='base'}
profiles=list(oldbase)
assert all(abs(avg[p,'base'][m]-float(oldbase[p][m]))<.00001 for m in metrics for p in profiles)
def allowed(v,b):
    return (all(v[m]<=1.05*b[m] for m in ('jitter_mm','ripple_mm_s','step95_mm')) and
            all(v[m]<=b[m]+.5 for m in ('stop_mm','turn_mm','error_mm')) and
            v['accepted']>=.995*b['accepted'])
def summary(p,k):
    v,b=avg[p,k],avg[p,'base']
    return dict(profile=p,case=k,**dict(zip(fields,cases[k])),runs=len(groups[p,k]),ok=allowed(v,b),
        gain_ms=round(b['lag_ms']-v['lag_ms'],5),
        **{m:round(v[m],5) for m in metrics})
table(here/'motion.csv',[summary(p,c) for p,c in avg])
table(here/'noise.csv',[dict(profile=p,case=c,sigma_mm=s,
    jitter_mm=round(st.mean(x['jitter_mm'] for sid,x in items.items() if sid[1]==s),6))
    for (p,c),items in groups.items() if p in ('verify','verifyNoPreview') for s in (.6,1.5,3)])
print('PASS same baseline as P0,',len(rows),'runs across',len(cases),'settings')
def effect(p,k):
    rows=groups[p,k]
    diffs={}
    for sid,v in rows.items():
        diffs.setdefault(sid[0],[]).append(groups[p,'base'][sid]['lag_ms']-v['lag_ms'])
    blocks=list(map(st.mean,diffs.values()))
    rng=random.Random(1216)
    boot=sorted(sum(rng.choices(blocks,k=len(blocks)))/len(blocks) for _ in range(2000))
    changes={m+'_pct':round(100*(avg[p,k][m]/avg[p,'base'][m]-1),4)
             for m in ('jitter_mm','ripple_mm_s','step95_mm')}
    return dict(case=k,profile=p,seed_blocks=len(blocks),gain_ms=round(st.mean(blocks),5),
                lo95=round(boot[49],5),hi95=round(boot[1949],5),**changes)
effects=[effect(p,k) for k in cases for p in ('primary','verify','verifyNoPreview')]
table(here/'motion_paired.csv',effects)
for k in cases:
    fails=[p for p in profiles if not allowed(avg[p,k],avg[p,'base'])]
    v=summary('primary',k)
    print(f"{k:12} gain={v['gain_ms']:+.3f} jitter={v['jitter_mm']:.3f} step={v['step95_mm']:.3f} failed={len(fails)}")
