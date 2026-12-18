"""Paired P0/P1 parameter comparison on the P0 timeline. Run from project root."""
from pathlib import Path
import sys,hashlib,statistics as st,re
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import src,old,read,table,replace_once,compile_and_run
scratch=bench.scratch=root/'.codex-tmp'/here.name
scratch.mkdir(exist_ok=True)
source=src/'Stereo/TabletopVisualFollow.cs'
control=scratch/'TabletopVisualFollow.cs'
def original(file):
    return file.exists() and hashlib.sha256(file.read_bytes()).hexdigest()=='aa1cbee782b8a3f228eeccb5ac7bf82e7e34ba687f588a2e9e99962b6f213cec'
if not original(control):
    # Reconstruct the exact previous version locally without touching Assets.
    baseline=source.read_text(encoding='utf8')
    if not original(source):
        baseline=replace_once(baseline,'                    // Tune the speed range and display response together. Both affect jitter.\n','')
        baseline=replace_once(baseline,'.025f, .23f, velocity.magnitude','.025f, .26f, velocity.magnitude')
        baseline=replace_once(baseline,'.037f, .023f, motion','.042f, .023f, motion')
    control.write_bytes(baseline.encode())
assert original(control)
trial=control.read_text(encoding='utf-8-sig')
for a,b in [
    ('public sealed class TabletopVisualFollow\n    {',
     'public sealed class TrialFollow\n    {\n        public float A0,A1,B0,B1;'),
    ('Mathf.InverseLerp(.025f, .26f, velocity.magnitude)','Mathf.InverseLerp(A0, A1, velocity.magnitude)'),
    ('Mathf.Lerp(.002f, .0005f, motion)','Mathf.Lerp(B0, .0005f, motion)'),
    ('Mathf.Lerp(.042f, .023f, motion)','Mathf.Lerp(B1, .023f, motion)')]:
    trial=replace_once(trial,a,b)
(scratch/'Trial.cs').write_text(trial,encoding='utf8')
cases={'base':(25,260,2,42)}
for high in (220,230,240,250,260):
    for beta in (35,37,38,39,40,41,42):
        for dead in (1.5,2):
            if (high,beta,dead)!=(260,42,2):
                cases[f'v{high}b{beta}d{dead}']=(25,high,dead,beta)
(scratch/'cases.txt').write_text(''.join(k+','+','.join(map(str,v))+'\n' for k,v in cases.items()))
(scratch/'send.txt').write_text(''.join(f'{int(t)*.001:.3f}\n' for t in (old/'send-ms.txt').read_text().splitlines()))
compile_and_run('Joint',[control,scratch/'Trial.cs',old/'Replay.cs'],'cases.txt','send.txt','raw.csv')
groups={}
for r in read(scratch/'raw.csv'):
    key=(r['profile'],r['case'])
    groups.setdefault(key,[]).append({k:float(v) for k,v in list(r.items())[4:]})
avg={(p,c):{m:st.mean(x[m] for x in items) for m in items[0]} for (p,c),items in groups.items()}
originals={r['profile']:r for r in read(old/'summary.csv') if r['case']=='base'}
assert all(abs(avg[p,'base'][k]-float(originals[p][k]))<1e-5 for p in originals for k in avg[p,'base'])
def summary(p,c):
    v=avg[p,c]
    b=avg[p,'base']
    good=(all(v[m]<=1.05*b[m] for m in ('jitter_mm','ripple_mm_s','step95_mm')) and
            all(v[m]<=b[m]+.5 for m in ('stop_mm','turn_mm','error_mm')) and
            v['accepted']>=.995*b['accepted'])
    return dict(profile=p,case=c,pass_group=good,runs=len(groups[p,c]),gain_ms=round(b['lag_ms']-v['lag_ms'],5),
        jitter_pct=round(100*(v['jitter_mm']/b['jitter_mm']-1),4),**{m:round(x,5) for m,x in v.items()})
results=[summary(p,c) for p,c in groups]
assert sum(r['runs'] for r in results)==612*len(cases)
table(here/'combined.csv',results)
best=[]
for c in cases:
    r=summary('primary',c)
    fails=[p for p in originals if not summary(p,c)['pass_group']]
    if not fails:best.append((r['gain_ms'],c))
    if c in ['v220b35d2','v220b35d1.5','v220b42d2','v220b42d1.5','v260b35d2','v230b40d2']:
        print(c,r['gain_ms'],r['jitter_pct'],max(summary(p,c)['jitter_pct'] for p in originals),fails)
print('fastest passing:',sorted(best,reverse=True)[:10])
if not original(source):
    k='v230b37d2'
    (scratch/'verify.txt').write_text('base,'+','.join(map(str,cases[k]))+'\n')
    compile_and_run('Verified',[source,scratch/'Trial.cs',old/'Replay.cs'],'verify.txt','send.txt','verified.csv')
    expected=[r for r in read(scratch/'raw.csv') if r['case']==k]
    assert [list(r.values())[1:] for r in expected]==[list(r.values())[1:] for r in read(scratch/'verified.csv')]
    print('PASS runtime matches selected configuration',k)
    # Keep the chosen configuration fixed when testing on fresh seeds.
    extra,n=re.subn(r'(Test\("\w+",)(\d+),',lambda m:m[1]+str(10000+int(m[2]))+',',
                    (old/'Replay.cs').read_text(encoding='utf-8-sig'))
    assert n==10
    (scratch/'Fresh.cs').write_text(extra,encoding='utf8')
    (scratch/'fresh.txt').write_text('base,25,260,2,42\n'+k+',25,230,2,37\n')
    compile_and_run('Fresh',[control,scratch/'Trial.cs',scratch/'Fresh.cs'],'fresh.txt','send.txt','fresh.csv')
    groups={}
    for r in read(scratch/'fresh.csv'):
        key=(r['profile'],r['case'])
        groups.setdefault(key,[]).append({m:float(v) for m,v in list(r.items())[4:]})
    avg={(p,c):{m:st.mean(x[m] for x in items) for m in items[0]} for (p,c),items in groups.items()}
    extra=[summary(p,c) for p,c in groups]
    assert sum(r['runs'] for r in extra)==1224
    table(here/'fresh.csv',extra)
    print('Independent profiles:',[(r['profile'],r['pass_group'],r['gain_ms'],r['jitter_pct']) for r in extra if r['case']==k])
