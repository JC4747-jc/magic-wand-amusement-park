"""Check a lost-frame recovery on identical targets. Separate from real-video results."""
from pathlib import Path
import sys
from collections import defaultdict
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
tmp=bench.scratch=bench.root/'.codex-tmp'/here.name
tmp.mkdir(exist_ok=True)
stereo=bench.src/'Stereo'
code=(here.parent/'follow-b1-20261218/Stereo.cs').read_text(encoding='utf8')
for a,b in [
 ('new[]{0,5,8,12}', 'new[]{12}'),
 ('int entry=scene=="twin1"?1:scene=="twin6"?6:9;', 'int entry=9; hidden=scene.Contains("gap") && i==8;'),
 ('x-18 : x', 'x-(scene.StartsWith("twin")?int.Parse(scene.Substring(scene.Length-2)):18) : x'),
 ('new[]{45,135}', 'new[]{45,135,180,240}'),
 ('out box);','out box,true);'),
 ('out var m,allowNarrow:true) && m.depth.valid)', '''out var m,allowNarrow:true,follow:new StereoFollowDepth {
                enabled=true,earlyExit=true,age=t-b.seed,expectedZ=b.origin.z,expectedU=320,expectedV=240,
                verifiedHeight=.15f,fy=Focal }) && m.depth.valid && !m.depthConflict)'''),
 ('"short","medium","long","partial","brief","late","noDepth","bad78","other","twin1","twin6","twin"',
 '"gap","twin18","twingap10","twingap16","twingap18","twingap20","twingap26"')
]:
    code=bench.replace_once(code,a,b)
sources=[stereo/(n+'.cs') for n in ['LighterAppearanceTrack','StereoFollowDepth','StereoMeasurementCache','StereoPatchMatcher','TabletopVisualFollow']]
results=[]
for label,tracker in [('118',here/'ShortVisualTrack.118.cs'),('119',stereo/'ShortVisualTrack.cs')]:
    program=tmp/'Negative.cs'
    branch=code
    if label=='119':
        branch=bench.replace_once(branch,'out box,true);','out box,true,true);')
        branch=bench.replace_once(branch,'if(Vector3.Distance(raw,b.origin)<=Mathf.Min(.12f,.015f+1.2f*(t-b.seed)))',
           '''if(Vector3.Distance(raw,b.origin)<=Mathf.Min(.12f,.015f+1.2f*(t-b.seed)) &&
               (!b.tr.RecoveryCandidate || b.tr.CheckRecovery(raw,Mathf.Abs(m.depth.depthMeters-b.origin.z),
                      m.depth.acceptedSamples,m.depth.confidence)))''')
    program.write_text(branch,encoding='utf8')
    bench.compile_and_run('Negative',sources+[tracker,bench.src/'ObjectDetectionEvent.cs',program],
                          tmp.parent/'follow-b1-20261218/patches.bin',label+'-negative.csv','seeds.csv')
    groups=defaultdict(list)
    for r in bench.read(tmp/(label+'-negative.csv')):
        if int(r['local']) and int(r['frame'])>=9:groups[r['scene']].append(r)
    for scene,rows in groups.items():
        bad=[r for r in rows if int(r['used']) and not int(r['good'])]
        def windows(records): return len(set((r['hz'],r['texture'],r['px_s']) for r in records))
        results.append(dict(version=label,scene=scene,windows=windows(rows),bad_windows=windows(bad),wrong=len(bad),
            good=sum(int(r['good']) for r in rows)))
        print(results[-1])
bench.table(here/'negative.csv',results)
