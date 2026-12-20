from PIL import Image
from pathlib import Path as P
import json,hashlib,subprocess
d=P('Reports/room-pigment-live-20261221')
prior=d.parent/'park-tap-20261221'
rev='f1ba733afc56041c9898529bae652d6f80f57256'
stats={}
for folder in (prior,d):
    src=folder/'room-r1-room-main.png'
    check=folder/'room-r1-checks.json'
    if folder==prior:
        src=d/"before.png"
        for f in (check,):
            assert f.read_bytes()==subprocess.check_output(['git','show',rev+':'+f.as_posix()])
    report=json.loads(check.read_bytes())
    assert report['hashes']['frame.png']=='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    assert digest==report['hashes']['room-main.png']
    im=Image.open(src)
    assert im.size==(1024,1024) and im.mode=='RGBA'
    # Right of lake and below jellyfish. Semi-transparent markers may contribute.
    region=im.crop((690,560,850,710)).getchannel('A')
    hist=region.histogram()
    stats[folder.name]=dict(hash=digest,pixels=sum(hist[32:191]),alphaArea=round(sum(i*hist[i] for i in range(32,191))/255,1))
print(stats)
assert stats[d.name]['pixels']>stats[prior.name]['pixels']
(d/'coverage.json').write_text(json.dumps(stats,indent=2))
