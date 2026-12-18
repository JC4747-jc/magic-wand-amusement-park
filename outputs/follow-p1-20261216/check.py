"""Cross-check cached detector outputs, paired controls and sparse device measurements."""
import re
from bench import read,here,root,table

windows=read(here.parent/'pico-yolo-fps60-20261214/device-2248/windows.csv')
logged=[]
for version,suffix,count in [('1.10.10','',27),('1.10.9','109',40)]:
    d=[r for r in windows if r['version']==version and r['sinceSummon']=='True']
    lines=(root/'.codex-tmp'/d[0]['log']).read_text(encoding='utf8',errors='replace').splitlines()
    print(version,'complete post-summon windows:',len(d))
    for metric in ('overlapCompeting','tieApplied'):
        print(metric, sum(int(re.search(metric+r'=(\d+)',lines[int(r['line'])-1])[1]) for r in d))
    def boxes(row):
        for i in range(int(row['count'])):
            yield [float(row[k+'_'+str(i)]) for k in ('x1','y1','x2','y2','confidence')]
    candidates={r['frame']:list(boxes(r)) for r in read(here/f'candidates{suffix}.csv')}
    n=0
    for i,line in enumerate(lines,1):
        m=re.search(r'\[StereoMeasure\] frame=(\d+) conf=([.\d]+) bbox=\(([^\)]+)\)',line)
        if not m: continue
        fid,conf,coords=m.groups()
        expected=list(map(float,coords.split(',')))
        errors=[(max(abs(x-y) for x,y in zip(expected,b)),abs(float(conf)-b[4]))
                for b in candidates[fid]]
        err,score=min(errors)
        assert err<=.05001 and score<=.000501, (version,fid,err,score)
        logged.append(dict(version=version,line=i,frame=fid,maxCoordError_px=round(err,6),confError=round(score,7)))
        n+=1
    assert n==count
    ties=[r for r in read(here/f'ambiguities{suffix}.csv') if r['profile']=='real0']
    same=[r for r in ties if r['topBothBlue']=='1' and float(r['topPairIoU'])>=.90]
    print('matched log entries:',n,'near-identical top pair:',len(same),'of',len(ties))
    ass=read(here/f'association{suffix}.csv')
    assert len({r['case'] for r in ass})==33
    for r in ass:
        assert int(r['samples'])==int(r['targetIncluded'])+int(r['targetAbsent'])
        assert int(r['targetIncluded'])==sum(int(r[k]) for k in ('hit','wait','wrongWithTarget'))
    for variant in ['base','dup90','dup95','gap10']:
        sel=next(r for r in ass if r['case']==variant and r['profile']=='real0')
        print(variant,sel['hit'],sel['targetIncluded'],sel['wrongWithoutTarget'])
table(here/'logged.csv',logged)

motion=read(here/'motion.csv')
assert len(motion)==530 and sum(int(r['runs']) for r in motion)==32436
baselines={r['profile']:r for r in motion if r['case']=='base'}
passing={r['case'] for r in motion}-{r['case'] for r in motion if r['ok']=='False'}
print('fastest passing:',max((float(r['gain_ms']),r['case']) for r in motion
                             if r['profile']=='primary' and r['case'] in passing))
for r in motion:
    b=baselines[r['profile']]
    if r['case'].startswith('period'):
        assert all(r[k]==b[k] for k in list(r)[9:])
    if r['case']=='high220':
        assert r['accepted']==b['accepted']
print('PASS')
