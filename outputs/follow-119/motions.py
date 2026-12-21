"""A fixed-depth stereo check of both recovery branches and same-depth swaps."""
from pathlib import Path
from collections import defaultdict
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench

tmp=bench.scratch=bench.root/'.codex-tmp'/here.name
tmp.mkdir(exist_ok=True)
stereo=bench.src/'Stereo'
sources=[stereo/(n+'.cs') for n in ['LighterAppearanceTrack','StereoFollowDepth','StereoMeasurementCache','StereoPatchMatcher','TabletopVisualFollow']]
out=[]
for label,tracker in [('118',here/'ShortVisualTrack.118.cs'),('119',stereo/'ShortVisualTrack.cs')]:
    program=tmp/'MotionStereo.cs'
    program.write_text(('#define ADAPTIVE\n' if label=='119' else '')+
                       (here/'MotionStereo.cs').read_text(encoding='utf8'),encoding='utf8')
    path=tmp/f'motions-{label}.csv'
    bench.compile_and_run('MotionStereo',sources+[tracker,bench.src/'ObjectDetectionEvent.cs',program],
                          tmp.parent/'follow-b1-20261218/patches.bin',path)
    groups=defaultdict(list)
    for row in bench.read(path):
        groups[row['motion'],row['hz'],row['shift']].append(row)
    for (motion,hz,shift),rows in groups.items():
        used=[r for r in rows if int(r['applied'])]
        def windows(records):
            return len({(r['patch'],r['axis']) for r in records})
        out.append(dict(version=label,motion=motion,hz=hz,shift=shift,windows=windows(rows),
                        applied_windows=windows(used),first_applied=sum(r['step']=='0' for r in used),
                        applied_frames=len(used),frames=len(rows),via_recovery=sum(int(r['recovery']) for r in used)))
        print(out[-1])
bench.table(here/'motion-stereo.csv',out)
