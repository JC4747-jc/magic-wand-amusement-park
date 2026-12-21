"""Plot sector zero against time relative to each accepted pose change."""
from pathlib import Path
d=Path(__file__).resolve().parent
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="330" viewBox="0 0 880 330">',
'<rect width="100%" height="100%" fill="#101c22"/><g font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#eaf8f6">']
for j,title in enumerate(['再次画圈','横挥打断']):
 x=62+425*j
 svg.append(f'<text x="{x}" y="34" font-size="19">{title} · 第一组枝条</text>')
 for a in [0,-3,-6,-9,-12]:
  y=75-14*a
  svg.append(f'<path d="M{x} {y}h350" stroke="#304149"/><text x="{x-12}" y="{y+5}" text-anchor="end">{a}°</text>')
 for t in [-50,0,50,100,150,200]:
  xx=x+(t+50)*1.4
  svg.append(f'<text x="{xx}" y="269" text-anchor="middle">{t}</text>')
  if not t:svg.append(f'<path d="M{xx} 52V249" stroke="#c6d7db" stroke-dasharray="3 5"/>')
 for prefix,color in [('baseline-','#ffa779'),('','#60ebcc')]:
  rows=[list(map(float,l.split())) for l in (d/(prefix+'interrupt.tsv')).read_text().splitlines()]
  zero=next(r[0] for r in rows if r[2]==j+2)
  points=' '.join(f'{x+70+1400*(r[0]-zero):.1f},{75-14*r[5]:.1f}' for r in rows if -.05<=r[0]-zero<=.2)
  svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3" fill="none"/>')
svg.append('<text x="62" y="307" fill="#ffa779">旧版</text><text x="122" y="307" fill="#60ebcc">新版</text><text x="225" y="307">时间（毫秒）　虚线表示新动作生效</text></g></svg>')
(d/'interrupt.svg').write_text('\n'.join(svg),encoding='utf8')
