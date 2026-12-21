"""Compare the archived, cached and motion-checked tracker on paired inputs."""
from pathlib import Path
import subprocess,sys,csv,tempfile,statistics as st
from collections import defaultdict
import cv2
lab=Path(__file__).resolve().parent
b1=lab.parent/'follow-b1-20261218'
source=(b1/'run.py').read_text(encoding='utf8').split('    # Pick six')[0]
exec(compile(source+'    return images,ids,tasks\n',str(b1/'run.py'),'exec'))
legacy=subprocess.check_output(['git','show','8e6c1cf:Assets/Scripts/Perception/Stereo/ShortVisualTrack.cs'],cwd=root).decode('utf-8-sig')
(tmp/'ArchivedTrack.cs').write_text(legacy.replace('ShortVisualTrack','ArchivedTrack'),encoding='utf8')
with tempfile.TemporaryDirectory(dir=tmp) as folder:
    path=Path(folder)/'images.bin'
    with path.open('wb') as out,(tmp/'input.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        for v,folder in [(110,'ab110-20261214-224706'),(109,'ab109-20261214-222206')]:
            images,ids,tasks=archived(v,folder,[])
            prev=None
            for row in tasks:
                i,j=row[:2]
                for idx in ([i,j] if i!=prev else [j]):
                    a=cv2.imread(str(images[ids[idx]-1]))
                    out.write(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).tobytes())
                prev=i
                writer.writerow([v,*row])
    compile_and_run('LocalHistory',tracker+[tmp/'ArchivedTrack.cs',lab/'LocalHistory.cs'],path,'input.csv','local.csv')
rows=read(tmp/'local.csv')
expected={(r['recording'],r['seed'],r['frame']):r for r in read(b1/'left-events.csv') if r['cap']=='12'}
assert len(rows)==len(expected)
for r in rows:
    base=expected[r['video'],r['seed'],r['frame']]
    assert r['old']==base['found'] and r['attempt']==base['attempt']
    r['blue']=base['blue']
summary=[]
for v in ['110','109']:
    batch=[r for r in rows if r['video']==v]
    for mode in ['old','cached','checked']:
        field='old' if mode=='cached' else mode
        times=[float(r[mode+'_us']) for r in batch[6:]]
        hits=[r for r in batch if int(r[field])]
        summary.append(dict(video=v,mode=mode,searches=len(batch),hits=len(hits),
                            blue=sum(float(r['blue'])>=.18 for r in hits),
                            median_us=round(st.median(times),2),p95_us=round(sorted(times)[math.ceil(.95*len(times))-1],2)))
        print(summary[-1],flush=True)
table(lab/'local-history.csv',summary)

cs=(b1/'Stereo.cs').read_text(encoding='utf8')
for a,b in [
    ('new[]{0,5,8,12}', 'new[]{12,13,14}'),
    ('b.tr.Attempts<b.cap','b.tr.Attempts<12'),
    ('out box);','out box,b.cap==14);'),
    ('bool local=i>0 && i<=missing;', '''bool local=i>0 && i<=missing;
            if(scene=="stop" && i>4) x=320+Mathf.RoundToInt(speed*4f/hz);
            if(scene=="reverse" && i>4) x=320+Mathf.RoundToInt(speed*(8-i)/(float)hz);'''),
    ('"twin1","twin6","twin"','"twin1","twin6","twin","stop","reverse","twinNear","twinFar","twinOpposite"'),
    ('x-18 : x','x-(scene=="twinNear"?10:scene=="twinFar"?26:scene=="twinOpposite"?-18:18) : x'),
    ('out var m,allowNarrow:true) && m.depth.valid)', '''out var m,allowNarrow:true,follow:new StereoFollowDepth {
                     enabled=true,earlyExit=b.cap>=13,age=t-b.seed,expectedZ=b.origin.z,expectedU=320,expectedV=240,
                     verifiedHeight=.15f,fy=Focal }) && m.depth.valid && !m.depthConflict)''')
]:
    cs=bench.replace_once(cs,a,b)
(tmp/'Trial.cs').write_text(cs,encoding='utf8')
sources=tracker+[stereo/(s+'.cs') for s in ('StereoFollowDepth','StereoMeasurementCache','StereoPatchMatcher','TabletopVisualFollow')]
compile_and_run('Trial',sources+[src/'ObjectDetectionEvent.cs',tmp/'Trial.cs'],tmp.parent/b1.name/'patches.bin','stereo.csv','seeds.csv')
groups=defaultdict(list)
for r in read(tmp/'stereo.csv'):
    if r['local']=='1':groups[r['scene'],r['cap']].append(r)
summary=[]
for (scene,cap),data in groups.items():
    windows={(r['hz'],r['px_s'],r['texture']) for r in data}
    bad=[r for r in data if int(r['used']) and not int(r['good'])]
    summary.append(dict(scene=scene,mode={'12':'baseline','13':'cross','14':'checked'}[cap],windows=len(windows),
                   good=sum(int(r['good']) for r in data),bad=len(bad),
                   bad_windows=len({(r['hz'],r['px_s'],r['texture']) for r in bad})))
    if cap!='13':print(summary[-1])
table(lab/'local-stereo.csv',summary)
