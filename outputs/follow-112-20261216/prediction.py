"""Controlled replay of the actual display-only prediction. No project changes."""
import sys,statistics as st,math,re
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import root,src,old,replace_once,compile_and_run,table,read
temp=bench.scratch=root/'.codex-tmp'/here.name
temp.mkdir(exist_ok=True)
code=(old/'Replay.cs').read_text(encoding='utf8')
code=code[:code.index('        var f = new TrialFollow')]+'''        float lead = float.Parse(line[0]) * .001f;
        var f = new TabletopVisualFollow { AverageMeasurements=true };
        float overshoot=0, peakLead=0;
        int active=0;
'''+code[code.index('        var baseline = '):]
code=replace_once(code,'line[0]=="base"','lead==0')
code=replace_once(code,'display=TrialFollow.RenderStep(old,showing?preview:f.Position,frame.dt,f.RenderTimeConstant);','''var offset=isYolo && !showing ? f.Prediction(frame.now,lead) : Vector3.zero;
            if(offset.sqrMagnitude>0) active++;
            peakLead=Math.Max(peakLead,offset.magnitude);
            display=TabletopVisualFollow.RenderStep(old,showing?preview:f.Position+offset,frame.dt,f.RenderTimeConstant);
            for(int j=0;j<end.Length;j++) {
                if(frame.now>=end[j] && frame.now<=end[j]+.3 && (j==0 || j==2 || j==4))
                    overshoot=Math.Max(overshoot,Vector3.Dot(display-frame.truth,Velocity(j).normalized));
            }''')
code=replace_once(code,'previewFrames,tr.frames.Count}));','previewFrames,tr.frames.Count,overshoot*1000,active,peakLead*1000}));')
code=replace_once(code,'preview_frames,frames");','preview_frames,frames,overshoot_mm,lead_frames,peakLead_mm");')
code=replace_once(code,'Test("verifyNoPreview",1000,48,11.98,89,.08137,0);','''Test("verifyNoPreview",1000,48,11.98,89,.08137,0);
            Test("new",26000,48,11.98,89,.08137,272.0/328.0);
            Test("newNoPreview",27000,48,11.98,89,.08137,0);''')
mode=sys.argv[1] if len(sys.argv)>1 else 'fixed'
fresh=mode.endswith(('-confirm','-new','-holdout')) or mode=='confirm'
if mode in ('ramp','scaled'):
    code=replace_once(code,'bool isYolo=false;','bool isYolo=false; float arrived=0;')
    code=replace_once(code,'if(isYolo) lastVerified=p.capture;', 'if(isYolo) {lastVerified=p.capture; arrived=frame.now;}')
    if mode=='ramp':
        code=replace_once(code,'f.Prediction(frame.now,lead)','f.Prediction(frame.now,Mathf.Min(lead,frame.now-arrived))')
    else:
        code=replace_once(code,'f.Prediction(frame.now,lead)','f.Prediction(frame.now,lead*Mathf.Clamp01((frame.now-arrived)/(.5f*f.SamplePeriod)))')
elif mode.startswith('cap'):
    cap=int(mode[3:])
    code=replace_once(code,'f.Prediction(frame.now,lead)',f'Vector3.ClampMagnitude(f.Prediction(frame.now,lead), .00{cap}f)')
elif mode=='confirm' or mode.startswith(('guard','final')):
    assert 'predictionMs: 20' in (root/'Assets/Scenes/BridgeStereoFusion.unity').read_text(encoding='utf8')
    locator=(src/'Stereo/StereoYoloLocator.cs').read_text(encoding='utf8')
    assert 'const float MaxDisplayLead = .002f;' in locator
    new='Vector3.ClampMagnitude(f.Prediction(frame.now,lead), .002f)'
    if mode.startswith('guard'):
        new+=' * (1f-Mathf.InverseLerp(.10f,.16f,f.SamplePeriod))'
    if mode.startswith('final'):
        new+=' * (1f-Mathf.InverseLerp(.10f,.125f,f.SamplePeriod))'
    code=replace_once(code,'f.Prediction(frame.now,lead)',new)
else:
    assert mode=='fixed'
if fresh:
    code=code[:code.index('            Test("primary"')]+'''            Test("fresh",47000,80,11.98,89,.08137,272.0/328.0);
            Test("freshNoPreview",48000,80,11.98,89,.08137,0);
            Test("freshSparse",49000,80,6.2,89,.0793,11.0/14.0);
            Test("fresh20",50000,80,20,89,.08137,272.0/328.0);
            Test("fresh72",51000,80,11.98,72,.08137,272.0/328.0);
''' + code[code.index('        }\n        Console.WriteLine("PASS original'):]
    if mode.endswith(('-new','-holdout')):
        code=re.sub(r'(Test\("\w+",)(\d+),',lambda m:m[1]+str(30000+int(m[2]))+',',code)
        code=replace_once(code,'Test("fresh20",','Test("fresh8",90000,80,8,89,.08137,0);\n            Test("fresh20",')
    if mode.endswith('-holdout'):
        code=re.sub(r'(Test\("\w+",)(\d+),',lambda m:m[1]+str(50000+int(m[2]))+',',code)
        code=replace_once(code,'Test("fresh20",','Test("fresh10",150000,80,10,89,.08137,0);\n            Test("fresh20",')
(temp/'Replay.cs').write_text(code,encoding='utf8')
(temp/'cases.txt').write_text(''.join(str(i)+'\n' for i in ((0,20) if fresh else range(0,36,5))))
(temp/'send.txt').write_text(''.join(f'{int(t)*.001:.3f}\n' for t in (old/'send-ms.txt').read_text().splitlines()))
compile_and_run('Prediction',[src/'Stereo/TabletopVisualFollow.cs',temp/'Replay.cs'],'cases.txt','send.txt','prediction.csv')
groups={}
for r in read(temp/'prediction.csv'):
    groups.setdefault((r['profile'],int(r['case'])),[]).append({k:float(v) for k,v in list(r.items())[4:]})
avg={(p,c):{m:st.mean(x[m] for x in items) for m in items[0]} for (p,c),items in groups.items()}
for r in read(here.parent/'follow-111-20261216/combined.csv'):
    if not fresh and r['case']=='v230b37d2':
        v=avg[r['profile'],0]
        assert all(abs(v[k]-float(r[k]))<1e-5 for k in v if k in r)
out=[]
for (p,c),v in avg.items():
    b=avg[p,0]
    assert all(v[k]==b[k] for k in ('accepted','preview_frames','inputs','frames','age_ms'))
    assert max(r['peakLead_mm'] for r in groups[p,c])<=15.001
    percentile=lambda a:sorted(r['overshoot_mm'] for r in groups[p,a])[math.ceil(.95*len(groups[p,a]))-1]
    good=(all(v[m]<=1.05*b[m] for m in ('jitter_mm','ripple_mm_s','step95_mm')) and
        all(v[m]<=b[m]+.5 for m in ('stop_mm','turn_mm','error_mm','overshoot_mm')) and
        percentile(c)<=percentile(0)+1.0)
    out.append(dict(profile=p,ms=c,runs=len(groups[p,c]),ok=good,gain_ms=round(b['lag_ms']-v['lag_ms'],4),
        overshoot95_mm=round(percentile(c),5),**{k:round(x,5) for k,x in v.items()}))
table(here/('prediction.csv' if mode=='fixed' else 'prediction-'+mode+'.csv'),out)
for r in out:
    if fresh:
        if r['ms']:print(*r.values())
    elif r['profile']=='primary':
        print(r['ms'],*[r[k] for k in 'gain_ms jitter_mm ripple_mm_s step95_mm stop_mm turn_mm overshoot95_mm'.split()],
              'failed',[x['profile'] for x in out if x['ms']==r['ms'] and not x['ok']])
