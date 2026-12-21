"""Run B3 plus a changed-geometry stress test with the production matcher and guard."""
from pathlib import Path
import csv, sys, tempfile
from collections import defaultdict
here = Path(__file__).resolve().parent
b3 = here.parent/'follow-b3-20261218'
# Use the original generator and archives. Redirect all generated data to scratch.
source = (b3/'run.py').read_text(encoding='utf8').split("matcher=src/")[0]
source = source.replace("here/'detections.csv'", "b3/'detections.csv'").replace("here/'verify-textures.csv'", "tmp/'verify-textures.csv'")
summary=[]
for cohort in ('first','verify','stress'):
    generator=source
    if cohort=='stress':
        # Keep verification textures. Change the planes, image edge and noise seed.
        for before,after in [('(24,36,44)','(22,30,40)'), ('1218000+d','7193000+d'),
                             ('motion+12*eye','motion+16*eye'),('shift=64*eye','shift=52*eye'),
                             ('edge36','edge30'), ("enumerate(read(b3/'detections.csv'))","enumerate([])")]:
            assert generator.count(before)==1,before
            generator=generator.replace(before,after)
    exec(compile(generator, str(b3/'run.py'), 'exec'))
    holdout = cohort!='first'
    prefix = 'verify-' if holdout else ''
    with tempfile.TemporaryDirectory(dir=tmp) as folder:
        data=Path(folder)/'pairs.bin'
        with data.open('wb') as f: cases=prepare(f)
        original=read(b3/(prefix+'inputs.csv')) if cohort!='stress' else [None]*len(cases)
        assert len(cases)==len(original)
        detections=read(b3/'detections.csv')
        with (tmp/'cases.csv').open('w',newline='') as out:
            writer=csv.writer(out)
            for r,old in zip(cases,original):
                if old: assert all(str(v)==old[k] for k,v in r.items()),(r,old)
                if r['scene']=='real':
                    d=detections[r['frame']]
                    h=float(d['y2'])-float(d['y1'])
                else: h=round(2.5*r['width'])
                writer.writerow([*r.values(),h])
        name=cohort+'-events.csv'
        bench.compile_and_run('CheckDepth',[src/'Stereo'/s for s in ('StereoPatchMatcher.cs','TabletopVisualFollow.cs','StereoFollowDepth.cs')]+[here/'CheckDepth.cs'],data,'cases.csv',tmp/name)
    prior={int(r['index']):r for r in read(b3/(prefix+'events.csv')) if r['mode']=='nine'} if cohort!='stress' else {}
    groups=defaultdict(list)
    for r in read(tmp/name):
        i=int(r['index'])
        if prior and r['mode']=='nine':
            assert all(r[k]==prior[i][k] for k in ('valid','applied','depth')), (r,prior[i])
        c=cases[i]
        scene=c['scene']
        real=scene=='real'
        valid=int(r['valid'])
        applied=int(r['applied'])
        err=abs(float(r['depth'])-c['z']) if valid and not real else 0
        good=bool(valid and err<=.010 and scene!='background' and not real)
        values=(valid,int(good),int(valid and err>.05),applied,applied*good,applied*(not good),int(r['conflict']),int(r['attempts']=='15'),int(r['attempts']=='5'),int(r['reason']=='RIGHT_EYE_OUT_OF_VIEW'))
        groups[scene,r['mode']].append(values)
        if scene not in ('real','background') and not scene.startswith('edge'):
            groups['positive',r['mode']].append(values)
    for (scene,mode),rows in groups.items():
        total=dict(zip('valid good big_error applied good_update bad_update conflict outer cross invisible'.split(),map(sum,zip(*rows))))
        if scene=='real':
            for key in ('good','big_error','applied','good_update','bad_update'): total[key]=''
        summary.append(dict(cohort=cohort,scene=scene,mode=mode,n=len(rows),**total))
        if scene in ('positive','edge36','edge30','background','dim','real') and mode in ('nine','release','cross'):
            print(cohort, scene,mode,len(rows),*total.values())
table(here/'summary.csv',summary)
