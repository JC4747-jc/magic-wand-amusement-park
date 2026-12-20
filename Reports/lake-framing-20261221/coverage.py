from pathlib import Path
from PIL import Image
import numpy as np
import hashlib,json,sys

d=Path(__file__).parent
tag=sys.argv[1]
out=d/('room-'+tag+'-checks.json')
checks=json.loads(out.read_text())
old=d.parent/'bridge-cooldown-20261221'/'room-r1-checks.json'
baseline=json.loads(old.read_text())
assert checks['inputs']==baseline['inputs'] and checks['actions']==baseline['actions']
def measure(path,source):
    alpha=np.array(Image.open(path).getchannel('A'))
    assert alpha.shape==(800,960)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest==source['hashes']['swan-lake-'+path.stem.split('-')[-1]+'.png']
    y,x=np.where(alpha>0)
    margins=[x.min(),959-x.max(),y.min(),799-y.max()]
    # Compare the central 20 percent of each half, away from torn corners.
    heights=[]
    for u in (.25,.75):
        i=round(x.min()+u*np.ptp(x))
        heights.append(int(np.median((alpha[:,i-9:i+10]>127).sum(axis=0))))
    # The bottom contains drifting drops and is asymmetric even head-on.
    # Estimate convergence from the full central sky edge instead.
    if source is baseline:return dict(sha256=digest,margins=list(map(int,margins)))
    cols=np.arange(int(x.min()+.2*np.ptp(x)),int(x.min()+.8*np.ptp(x)))
    sky=np.argmax(alpha[:,cols]>127,axis=0)
    assert sky.min()>0 and sky.max()<200
    slope=float(np.polyfit(cols,sky,1)[0])
    return dict(skySlope=slope,sha256=digest,margins=list(map(int,margins)),heights=heights,center=int(alpha[400,480]))
before=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-bridge-cooldown-20261221-room-r1')
data={'before':measure(before/'swan-lake-wall.png',baseline)}
assert data['before']['margins']==[0,0,0,0]
for view in ['left','wall','right']:
    v=data[view]=measure(d/f'room-{tag}-swan-lake-{view}.png',checks)
    print(view,v)
    assert min(v['margins'])>=32 and v['center']==255 and min(v['heights'])>450
assert data['left']['skySlope']>.06 and data['right']['skySlope']<-.06
assert abs(data['wall']['skySlope'])<.04
(d/'coverage.json').write_text(json.dumps(data,indent=2))
