from pathlib import Path
import hashlib,json,statistics
d=Path(__file__).resolve().parent
out={}
for folder in [d.parent/'rain-view-7377ddd5',d]:
 proof=json.loads((folder/'evidence.json').read_bytes())
 assert proof['anchor']==[.15,.2,.4]
 for p in ['rain.tsv','routes.cs.txt','stopped.png','Room-D.png','rain0.png','rain1.png','rain2.png']:
  assert hashlib.sha256((folder/p).read_bytes()).hexdigest()==proof['hashes'][p]
 rows=[list(map(float,l.split())) for l in (folder/'rain.tsv').read_text().splitlines()]
 actual=[r for r in rows if r[2]==0 and .5<=r[0]<=3.2]
 assert len(set(r[1] for r in actual))==24
 # Estimate only, using a rectangle around the visible shared menu in this view.
 menu=[r for r in actual if r[3]*768<258 and r[4]*768>115 and (1-r[6])*432<320 and (1-r[5])*432>188]
 widths=[(r[4]-r[3])*768 for r in actual]
 out[folder.name]=dict(timestamps=len(set(r[0] for r in actual)),observations=len(actual),fullyInside=sum(0<=r[3]<r[4]<=1 and 0<=r[5]<r[6]<=1 for r in actual),estimatedMenuOverlap=len(menu),medianWidthPx=round(statistics.median(widths),2))
print(out)
(d/'comparison.json').write_bytes(json.dumps(out,indent=2).encode())
