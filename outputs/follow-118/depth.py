"""Reuse the 1.10.17 stimuli, seeding, decisions and scoring without touching archived runs."""
from pathlib import Path
from statistics import median, fmean
from collections import defaultdict
import sys, math
here=Path(__file__).resolve().parent
old=here.parent/'follow-117-depth'
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
tmp=bench.root/'.codex-tmp'/here.name
tmp.mkdir(parents=True,exist_ok=True)
cs=(old/'CheckDepth.cs').read_text(encoding='utf8')
for a,b in [
    ('"nine","visibility","guard","release","cross"','"release","cross","checked"'),
    ('attempts,conflict,reason','attempts,conflict,reason,us'),
    ('for (int k=0; k<modes.Length; k++)','for(int j=0;j<modes.Length;j++)\n            { int k=(index+j)%modes.Length;'),
    ('enabled=k>0, earlyExit=k==4','enabled=true, earlyExit=k!=0'),
    ('if (k<2) sampling.requireConsensus=false;', 'if(k==1) sampling.checkCrossDepth=false;'),
    ('if (k<3) sampling.outerSpreadY=0;', '''if(index==0)
                    for(int warm=0;warm<20;warm++)
                        StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,fx,baseline,sx,sy,null,sampling);
                long start=System.Diagnostics.Stopwatch.GetTimestamp();'''),
    ('bool conflict=k>=2 && z.valid', '''double micros=(System.Diagnostics.Stopwatch.GetTimestamp()-start)*1e6/System.Diagnostics.Stopwatch.Frequency;
                bool conflict=z.valid'''),
    ('conflict?1:0,z.reason));','conflict?1:0,z.reason,micros.ToString("F3"))); }')
]:
    cs=bench.replace_once(cs,a,b)
(tmp/'Compare118.cs').write_text(cs,encoding='utf8')
driver=(old/'run.py').read_text(encoding='utf8')
driver=bench.replace_once(driver,"here/'CheckDepth.cs'","tmp/'Compare118.cs'")
driver=bench.replace_once(driver,"('nine','release','cross')","('release','checked')")
driver=bench.replace_once(driver,"here/'summary.csv'","here/'depth-summary.csv'")
exec(compile(driver,str(old/'run.py'),'exec'))
ref=bench.read(here.parent/'follow-117-depth/summary.csv')
for r in summary:
    if r['mode']=='checked':continue
    before=next(x for x in ref if all(x[k]==r[k] for k in ('cohort','mode','scene')))
    assert all(str(v)==before[k] for k,v in r.items()),(before,r)
stats=[]
for cohort in ('first','verify','stress'):
    groups=defaultdict(dict)
    for row in bench.read(tmp/(cohort+'-events.csv')):
        groups[int(row['index'])][row['mode']]=row
    accepted=0
    for group in groups.values():
        a,b=group['release'],group['checked']
        if b['attempts']!='5' and a['attempts']==b['attempts'] and a['valid']==b['valid']=='1':
            assert abs(float(a['depth'])-float(b['depth']))<.000001
        accepted+=a['applied']!=b['applied']
    print(cohort,'changes in application',accepted)
    for mode in ('release','cross','checked'):
        us=[float(g[mode]['us']) for g in groups.values()]
        stats.append(dict(cohort=cohort,mode=mode,n=len(us),mean_us=round(fmean(us),2),median_us=round(median(us),2),
                          p95_us=round(sorted(us)[math.ceil(.95*len(us))-1],2),
                          avg_probes=round(fmean(int(g[mode]['attempts']) for g in groups.values()),3),
                          applied_differences=accepted if mode=='checked' else ''))
bench.table(here/'depth-times.csv',stats)
