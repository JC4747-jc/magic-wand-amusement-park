from pathlib import Path
from PIL import Image
import hashlib,json,subprocess
d=Path(__file__).parent
base=d.parent/'bridge-taps-20261221'/'ParkRoom-1.png'
assert base.read_bytes()==subprocess.check_output(['git','show','d021894b8672599d10e91f09378574b1a186ceff:'+base.relative_to(Path.cwd()).as_posix()])
stats={}
for src in [base,d/'ParkRoom-1.png']:
    im=Image.open(src)
    assert im.size==(768,432) and im.mode=='RGBA'
    # Exclude left controls by region and opaque pixels by alpha. Marker edges may remain.
    pts=[(x,y,a) for y in range(145,380) for x in range(405,655)
         for a in [im.getpixel((x,y))[3]] if 32<=a<=190]
    rows=[y for x,y,a in pts]
    stats[src.parent.name+src.stem]=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
        pixels=len(pts),height=max(rows)-min(rows)+1,alphaArea=round(sum(a for x,y,a in pts)/255,1))
old,new=stats.values()
assert new['pixels']>3*old['pixels'] and new['alphaArea']>4*old['alphaArea']
(d/'coverage.json').write_text(json.dumps(stats,indent=2))
print(stats)

