"""Use Unity's runtime math to replay identical observations through both production filters."""
import hashlib
import math
import statistics as st
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'follow-p1-20261216'))
import bench
from bench import root, src, old, replace_once, compile_and_run, table, read

tmp = bench.scratch = root / '.codex-tmp' / here.name
tmp.mkdir(exist_ok=True)
production = src / 'Stereo/TabletopVisualFollow.cs'
code = production.read_text(encoding='utf8')
base = code[:code.index('                    // At high capture rates')] + (
    '                    Vector3 filtered = Vector3.Lerp(Position, point, 1f - Mathf.Exp(-elapsed / tau));\n'
    + code[code.index('                    if (Vector3.Distance(Position, filtered)'):])
base = ''.join(s for s in base.splitlines(True) if 'heldOffset' not in s)
# 1.10.15 exposes the staged move to the locator. These two helpers are never
# called by this standalone filter replay. Strip them for the archived hash.
if '        internal bool HasPendingMove' in base:
    base = base[:base.index('        internal bool HasPendingMove')] + base[base.index('        public void Reset('):]
assert hashlib.sha256(base.encode()).hexdigest() == 'd7824c32104ad8fa8a1082ad1808190b82630df10907dc1ce2d4875608a02338'
(tmp / 'Baseline.cs').write_text(base, encoding='utf8')

# Reuse the 16-second motion generator. Both runs use 1.10.13's display predictor.
replay = (old / 'Replay.cs').read_text(encoding='utf8')
replay = replay[:replay.index('        var f = new TrialFollow')] + '''        var f = new TabletopVisualFollow {AverageMeasurements=true};
        float overshoot=0;
''' + replay[replay.index('        Vector3 display=Truth'):]
replay = replay.replace('        baseline?.Reset(display);', '')
for end in ['                if (p.capture>=previewCap', '            var gap=frame.truth-display;']:
    replay = replay[:replay.index('if (baseline!=null)')].rstrip()+'\n'+replay[replay.index(end):]
replay = replace_once(replay, 'display=TrialFollow.RenderStep(old,showing?preview:f.Position,frame.dt,f.RenderTimeConstant);',
    '''var offset=isYolo && !showing ? Vector3.ClampMagnitude(f.Prediction(frame.now,.020f),.002f)
                * (1f-Mathf.InverseLerp(.10f,.125f,f.SamplePeriod)) : Vector3.zero;
            display=TabletopVisualFollow.RenderStep(old,showing?preview:f.Position+offset,frame.dt,f.RenderTimeConstant);
            for(int j=0;j<end.Length;j+=2)
                if(frame.now>=end[j] && frame.now<=end[j]+.3)
                    overshoot=Math.Max(overshoot,Vector3.Dot(display-frame.truth,Velocity(j).normalized));''')
replay = replace_once(replay, 'previewFrames,tr.frames.Count}));', 'previewFrames,tr.frames.Count,1000*overshoot}));')
replay = replace_once(replay, 'preview_frames,frames");', 'preview_frames,frames,overshoot_mm");')
replay = replay[:replay.index('        }\n        Console.WriteLine("PASS original')] + '''            Test("normal20",310000,32,20,89,.08137,0);
            Test("normal29",320000,32,28.9,89,.08137,0);
            for (int j=0;j<speed.Length;j++) speed[j]=Math.Sign(speed[j])*.01f;
            Test("slow6",330000,32,6.2,89,.0793,0);
            Test("slow12",340000,32,11.98,89,.08137,0);
            Test("slow16",350000,32,16,89,.08137,0);
            Test("slow20",360000,32,20,89,.08137,0);
            Test("slow29",370000,32,28.9,89,.08137,0);
            Test("slow29preview",380000,32,28.9,89,.08137,99.0/114.0);
            Test("slow72fps",390000,32,20,72,.08137,0);
            Test("fresh12",510000,64,11.98,89,.08137,0);
            Test("fresh16",520000,64,16,89,.08137,0);
            Test("fresh20",530000,64,20,89,.08137,0);
            Test("fresh29",540000,64,28.9,89,.08137,0);
            Test("fresh72",550000,64,20,72,.08137,0);
            Test("freshPreview",560000,64,28.9,89,.08137,99.0/114.0);
        }
        using (var file=new StreamWriter(args[3])) {
            file.WriteLine("hz,first_ms,changes,mean_error_mm,rest_error_mm");
            foreach(float hz in new[]{6.2f,11.98f,16f,20f,28.9f,42f,60f}) {
                var f=new TabletopVisualFollow {AverageMeasurements=true};
                f.Reset(Vector3.zero); f.Observe(Vector3.zero,0);
                float first=0, sum=0;
                int changes=0,n=0;
                for(int k=1;k<=4*hz;k++) {
                    float t=k/hz, x=Math.Min(t,3)*.01f;
                    var old=f.Position;
                    if(!f.Observe(Vector3.right*x,t)) throw new Exception("Ramp rejected");
                    if(t>3) continue;
                    if(old!=f.Position){changes++;if(first==0) first=t;}
                    sum+=Math.Abs(f.Position.x-x); n++;
                }
                file.WriteLine(string.Join(",",hz,1000*first,changes,1000*sum/n,1000*Math.Abs(.03f-f.Position.x)));
            }
        }
    }
}
'''
replay = replay.replace('static int comparedFrames;', '').replace(', refDisplay=display;', ';')
(tmp/'Replay.cs').write_text(replay, encoding='utf8')
(tmp/'send.txt').write_text(''.join(f'{int(t)*.001:.3f}\n' for t in (old/'send-ms.txt').read_text().splitlines()))
groups, ramps = {}, []
for label, source in [('v113', tmp/'Baseline.cs'), ('v114', production)]:
    (tmp/'variant.txt').write_text(label+'\n')
    compile_and_run(label, [source,tmp/'Replay.cs'],'variant.txt','send.txt',label+'.csv',label+'-ramp.csv')
    rows=read(tmp/(label+'.csv'))
    ramps.extend(dict(version=label,**r) for r in read(tmp/(label+'-ramp.csv')))
    if label=='v113':
        originals=rows
    else:
        assert len(rows)==len(originals)
        for a,b in zip(originals,rows):
            assert all(a[k]==b[k] for k in ('profile','seed','sigma_mm','inputs','frames'))
    for row in rows:
        for sigma in ('all',row['sigma_mm']):
            groups.setdefault((row['profile'],sigma,label),[]).append(row)
table(here/'ramp.csv',ramps)
summary=[]
for (profile,sigma,label),rows in groups.items():
    avg={k:round(st.mean(float(r[k]) for r in rows),6) for k in list(rows[0])[4:]}
    p95=sorted(float(r['overshoot_mm']) for r in rows)[math.ceil(len(rows)*.95)-1]
    summary.append(dict(profile=profile,sigma=sigma,version=label,runs=len(rows),overshoot95_mm=p95,**avg))
table(here/'results.csv',summary)
control={r['profile']:r for r in read(here.parent/'follow-112-20261216/prediction-final.csv') if r['ms']=='20'}
for r in summary:
    if r['version']=='v113' and r['sigma']=='all' and r['profile'] in control:
        assert all(abs(r[k]-float(control[r['profile']][k])) < .0001 for k in ('lag_ms','jitter_mm','error_mm','stop_mm','turn_mm','accepted'))
diffs=[]
for a in summary:
    if a['version']!='v113':
        continue
    b=next(x for x in summary if x['profile']==a['profile'] and x['sigma']==a['sigma'] and x['version']=='v114')
    ratios={k:100*(b[k]/a[k]-1) for k in ('jitter_mm','step95_mm','ripple_mm_s')}
    delta={k:b[k]-a[k] for k in ('error_mm','stop_mm','turn_mm','overshoot_mm')}
    peak=b['overshoot95_mm']-a['overshoot95_mm']
    ok=max(ratios.values())<=5 and max(delta.values())<=.5 and peak<=1 and b['accepted']>=.995*a['accepted']
    diffs.append(dict(profile=a['profile'],sigma=a['sigma'],ok=ok,runs=a['runs'],
                      **{k+'_pct':round(v,5) for k,v in ratios.items()},
                      **{k+'_delta':round(v,6) for k,v in delta.items()},
                      overshoot95_mm_delta=round(peak,6),accepted_delta=b['accepted']-a['accepted']))
table(here/'comparison.csv',diffs)
print('Paired traces:',len(originals),'Archived control verified')
print('Above screening thresholds:',[(r['profile'],r['sigma']) for r in diffs if not r['ok']])
