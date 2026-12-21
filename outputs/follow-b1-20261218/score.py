"""Score each known-identity window, retaining failures and missed updates."""
from collections import defaultdict
from statistics import fmean

def stereo_test(here,tmp,tracker,stereo,src,bench):
    sources=tracker+[stereo/(name+'.cs') for name in ('StereoMeasurementCache','StereoPatchMatcher','TabletopVisualFollow')]
    bench.compile_and_run('Stereo',sources+[src/'ObjectDetectionEvent.cs',here/'Stereo.cs'],'patches.bin','events.csv',here/'seed-checks.csv')
    score(here,tmp,bench)

def score(here,tmp,bench):
    grouped=defaultdict(list)
    events=bench.read(tmp/'events.csv')
    for r in events:
        key=tuple(r[k] for k in ('scene','hz','px_s','texture','cap'))
        grouped[key].append(r)
    textures=sum(r['depth_valid']=='True' for r in bench.read(here/'seed-checks.csv'))
    assert textures>0 and len(grouped)==12*2*2*textures*4
    trials=[]
    for key,rows in grouped.items():
        scene,hz,speed,tex,limit=key
        hz,limit,n=int(hz),int(limit),int(rows[0]['missing'])
        def values(k): return [int(r[k]) for r in rows]
        assert values('frame')==list(range(1,n+4))
        steps=[(i,a) for i,a in enumerate(values('attempt'),1) if a]
        assert len(steps)<=limit and all(i/hz<=.40001 and a==k for k,(i,a) in enumerate(steps,1))
        used,good=values('used'),values('good')
        assert all(g<=u for u,g in zip(used,good))
        if len(steps)>5: assert any(used[:5])
        if len(steps)>8: assert any(used[6:8])
        if len(steps)>10: assert any(used[8:10])
        if scene=='noDepth': assert len(steps)<=5 and not any(used[:5])
        if scene=='bad78': assert len(steps)<=8 and not any(used[6:8])
        times=[0]+[i for i,g in enumerate(good,1) if g]
        assert times[-1]==len(rows),key
        recover=0
        if scene in ('brief','late'):
            first=7 if scene=='brief' else 10
            recover=(min(t for t in times if t>=first)-first)*1000/hz
        trials.append(dict(scene=scene,hz=hz,px_s=speed,texture=tex,cap=limit,
            searches=len(steps),matches=sum(values('match')),depths=sum(values('depth')[:n]),
            local_used=sum(used[:n]),local_good=sum(good[:n]),local_bad=sum(used[:n])-sum(good[:n]),
            any_bad=int(used[:n]!=good[:n]),good_hz=sum(good)*hz/len(rows),
            longest_ms=max(b-a for a,b in zip(times,times[1:]))*1000/hz,
            recover_ms=recover if scene in ('brief','late') else '',
            held_error_mm=fmean(float(r['position_error_mm']) for r in rows[:n])))
    # Before the shorter budget runs out both branches must make identical
    # choices. With no permission to renew, a longer cap cannot add 3D points.
    for key,rows in grouped.items():
        scene,hz,speed,tex,cap=key
        if cap=='0': continue
        longest=grouped[(scene,hz,speed,tex,'12')]
        for a,b in zip(rows,longest):
            if a['local']=='0' or int(b['attempt'])>int(cap): break
            assert all(a[k]==b[k] for k in ('attempt','match','depth','used','good','position_error_mm'))
    summary=[]
    for scene in dict.fromkeys(r['scene'] for r in trials):
        for hz in ('all',30,42):
            for cap in (0,5,8,12):
                items=[r for r in trials if r['scene']==scene and r['cap']==cap and hz in ('all',r['hz'])]
                assert len(items)==textures*(4 if hz=='all' else 2)
                vals={k:round(fmean(r[k] for r in items),4) if items[0][k]!='' else ''
                      for k in list(items[0])[5:]}
                vals['bad_windows']=sum(r['any_bad'] for r in items)
                vals['worst_gap_ms']=round(max(r['longest_ms'] for r in items),4)
                vals['wrong_pct']=round(100*sum(r['local_bad'] for r in items)/sum(r['local_used'] for r in items),3) if vals['local_used'] else ''
                summary.append(dict(scene=scene,hz=hz,cap=cap,windows=len(items),**vals))
                if hz=='all':
                    print(scene,cap,*[vals[k] for k in ('searches','local_good','local_bad','good_hz','longest_ms','recover_ms','bad_windows')])
    bench.table(here/'stereo-events.csv',events)
    bench.table(here/'stereo-trials.csv',trials)
    bench.table(here/'stereo-summary.csv',summary)
