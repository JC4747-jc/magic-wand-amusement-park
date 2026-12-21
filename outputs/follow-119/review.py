"""Embed original JPEGs unchanged and draw switchable SVG annotations in a local page."""
from pathlib import Path
import base64,csv,json
here=Path(__file__).resolve().parent
def read(file):
    with file.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
images=sorted((here.parents[1]/'.codex-tmp/ab109-20261214-222206').glob('*.jpg'))
v9={}
for r in read(here.parent/'follow-112-20261216/boxes109.csv'):
    if r['model']=='v9' and r['index']=='0' and float(r['blue'])>=.18:
        a,b,c,d=[float(r[k]) for k in ['x1','y1','x2','y2']]
        v9[int(r['frame'])]=[a,b,c-a,d-b]
events={(r['test'],int(r['seed']),int(r['frame']),r['version']):r for r in read(here/'events.csv') if r['video']=='109'}
clips=[]
for key,first,last in [('natural',795,804),('masked',1044,1045),('masked',1568,1571)]:
    segment=[]
    for i in range(first,last+1):
        img=images[i-1]
        frame=dict(id=i,ms=int(img.stem.split('_')[2])-int(images[0].stem.split('_')[2]),
                   raw=base64.b64encode(img.read_bytes()).decode(),ref=v9.get(i))
        if i==first or (key=='natural' and i==last):
            frame.update(state='seed',old='seed',trial='seed')
        else:
            a,b,c=[events[key,first,i,v] for v in ['117','118','119']]
            frame.update(state=b['result'],old=a['result'],trial=c['result'],recovery=c['recovery']=='1')
            if a['result']=='hit':frame['box']=[float(a[k]) for k in ('x','y','w','h')]
            if b['pred_x']:frame['pred']=[float(b['pred_x']),float(b['pred_y']),float(b['limit'])]
            if b['residual']:frame.update(error=float(b['residual']),distance=float(b['from_last']))
        segment.append(frame)
    clips.append(segment)
assert [r['id'] for r in clips[0] if r['state']=='jump']==[800,801,802,803]
assert [r['id'] for clip in clips[1:] for r in clip if r['state']=='jump']==[1045,1570,1571]
assert [r['id'] for clip in clips for r in clip if r['trial']=='jump']==[1045]
assert [r['id'] for clip in clips for r in clip if r.get('recovery')]==[800,1570]
html=(here/'review.template.html').read_text(encoding='utf8')
(here/'review.html').write_text(html.replace('/*frames*/null',json.dumps(clips,separators=(',',':'))),encoding='utf8')
