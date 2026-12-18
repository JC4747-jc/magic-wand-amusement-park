"""Compare the preview handoff using the previous paired replay's display clock."""
import math
from pathlib import Path
import statistics as st
import subprocess
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'follow-p1-20261216'))
import bench
from bench import root, src, compile_and_run, read, table, replace_once

old = root/'.codex-tmp/follow-114-20261218'
if not (old/'Replay.cs').exists() or not (old/'send.txt').exists():
    subprocess.run([sys.executable, '-B', here.parent/'follow-114-20261218/replay.py'], check=True)
tmp = bench.scratch = root/'.codex-tmp'/here.name
tmp.mkdir(exist_ok=True)
code = (old/'Replay.cs').read_text()
code = replace_once(code, 'float overshoot=0;', '''float overshoot=0;
        bool original=line[0]=="old", final=line[0]=="final", local=false;
        double backward=0;''')
code = replace_once(code, 'if (p.capture>=previewCap || p.local) until=-1;',
    '''if (p.capture>=previewCap || (original && p.local)) until=-1;
                local=ok && p.local;''')
code = replace_once(code, 'bool showing = isYolo && frame.now<until;',
    'bool showing = (isYolo || !original) && frame.now<until;')
code = replace_once(code, 'display=TabletopVisualFollow.RenderStep(old,showing?preview:f.Position+offset,frame.dt,f.RenderTimeConstant);',
    '''Vector3 target=f.Position+offset;
            if(showing) {
                float w=1;
                if(line[0]=="fade16") w=Mathf.SmoothStep(0,1,(until-frame.now)/.016f);
                if(final && local) w=.8f;
                target=Vector3.Lerp(f.Position,preview,w);
            }
            float tau=final && until>0 && !showing && frame.now<until+.04f ? .065f : f.RenderTimeConstant;
            display=TabletopVisualFollow.RenderStep(old,target,frame.dt,tau);''')
code = replace_once(code, 'var velocity=Velocity(frame.motion);',
    '''var velocity=Velocity(frame.motion);
            backward+=Math.Max(0,-Vector3.Dot(display-old,velocity.normalized));''')
code = replace_once(code, '1000*overshoot}));','1000*overshoot,backward*1000/motionTime}));')
code = replace_once(code, 'frames,overshoot_mm");','frames,overshoot_mm,back_mm_s");')
code = code[:code.index('            Test("primary"')]+'''            Test("primary",100,24,11.98,89,.08137,272.0/328.0);
            Test("sparse",400,12,6.2,89.4,.0793,11.0/14.0);
            Test("dense",500,24,28.9,88.8,.0811,99.0/114.0);
            Test("irregular",600,24,18.2,89,.0829,49.0/90.0);
            Test("gaps",700,24,11.98,89,.08137,272.0/328.0);
            Test("fps72",800,24,11.98,72,.08137,272.0/328.0);
            Test("hz20",230000,24,20,89,.08137,272.0/328.0);
            Test("fresh12",660000,64,11.98,89,.08137,272.0/328.0);
            Test("fresh20",670000,64,20,89,.08137,272.0/328.0);
            Test("fresh29",680000,64,28.9,89,.08137,99.0/114.0);
            for(int j=0;j<speed.Length;j++) speed[j]=Math.Sign(speed[j])*.01f;
            Test("slowPreview",560000,64,28.9,89,.08137,99.0/114.0);
            Test("freshSlow",690000,64,20,72,.08137,272.0/328.0);
        }
    }
}
'''
(tmp/'Handoff.cs').write_text(code)
(tmp/'modes.txt').write_text('old\nordered\nfade16\nfinal\n')
compile_and_run('Handoff',[src/'Stereo/TabletopVisualFollow.cs',tmp/'Handoff.cs'],
                'modes.txt',old/'send.txt','handoff-raw.csv')
groups = {}
for r in read(tmp/'handoff-raw.csv'):
    groups.setdefault((r['profile'],r['case']),[]).append(r)
out = []
for (profile,mode),rows in groups.items():
    ref = groups[profile,'old']
    assert len(ref)==len(rows)
    assert all(a[k]==b[k] for a,b in zip(rows,ref) for k in ('seed','sigma_mm','accepted','inputs','frames'))
    p95=sorted(float(r['overshoot_mm']) for r in rows)[math.ceil(.95*len(rows))-1]
    row=dict(profile=profile,mode=mode,runs=len(rows),overshoot95_mm=p95,
             **{k:round(st.mean(float(r[k]) for r in rows),5) for k in list(rows[0])[4:]})
    out.append(row)
    if mode in ('old','final'):
        print(profile,mode,*[row[k] for k in ('error_mm','jitter_mm','ripple_mm_s','back_mm_s')])
table(here/'handoff.csv',out)
