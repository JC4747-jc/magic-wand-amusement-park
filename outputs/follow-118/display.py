"""Compare selective motion smoothing and the old A2 controls on matched traces."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
sweep=here.parent/'follow-a2-sweep-20261218/run.py'
source=sweep.read_text(encoding='utf8').split("if '--stages'")[0]
exec(compile(source,str(sweep),'exec'))
code=bench.replace_once(code,'tau * scale)', '''scale == .01f && !showing && tau != .065f
                ? f.MotionDisplayTimeConstant(frame.now) : scale == .01f ? tau : tau * scale)''')
# 1 = adaptive 95% during established motion. No change to preview or return.
for label,offset in [('display',0),('validation',1000000),('fresh',2200000)]:
    scores,_=run(label,[100,95,1],offset)
    if offset==1000000:
        old=bench.read(sweep.parent/'holdout-scores.csv')
        for line,baseline in zip(scores,old):
            assert all(str(v)==baseline[k] for k,v in line.items()),(line,baseline)
    assert scores[-1]['passed']==36, scores[-1]
