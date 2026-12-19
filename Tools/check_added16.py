"""Recheck service inputs, per-class matching and error locations for the 16 development photos."""
from pathlib import Path
from collections import Counter
from io import BytesIO
import json
from PIL import Image,ImageDraw
from six802 import batches,cache,require,canonical,sha,pinned,save,reports
from launch_added16 import launcher
from score_six_boxes import iou
from windows_statue_training_policy import digest

run='six-win-compare-added16-20261219-r1'
out=reports/run
local=cache/'artifacts'/run
pin='65de8101c70d8150d1b77a95a69cf15a8f970f424eefdaf4f5d9c1a640cae567'
focus={'configured','room-win-indoor-fit-20261219-1','statue-win-pose-20261218','statue-win-rider-20261218'}

def build():
    f=out/'comparison.json'
    raw=pinned(f if f.exists() else local/'report.json',pin)
    d=json.loads(raw)
    res=json.loads((out/'resources.json').read_bytes())
    require(res['exitCode']==0 and not res['guardStop'] and res['samples'] and
            res['runId']==d['run_id']==run and d['status']=='COMPARED_DEVELOPMENT_ONLY'
            and not d['accepted_for_deployment'],'run')
    require(res['launcherSha256']==sha(launcher()) and res['runnerSha256']==d['runner']==digest('Tools/probe_added16.py'),'guard')
    service=Path('object-detection-demo')
    for name,h in d['inputs'].items():
        pinned((Path('Tools') if name=='score_six_boxes.py' else service)/name,h)
    pinned(reports/'six802-20261219/manifest.json',d['archive'])
    photos={}
    for p,(batch,h) in batches.items():
        for r in json.loads(pinned(reports/batch/'binding.json',h))['records']:
            if r['status']=='pending-review':
                photos[r['key']]=(r,cache/batch/(str(r['source']['id'])+'.jpg'))
    require(len(photos)==16 and Counter(m['profile'] for m in d['models'].values())=={'room':9,'statue':6},'coverage')
    issues=[]
    totals={}
    tiles=[]
    for tag,m in d['models'].items():
        if tag=='configured':
            require(digest(service/'yolov8n.pt')==m['best'],tag)
        else:
            job=local.parent/tag
            require(digest(job/'report.json')==m['trainingReport'] and digest(job/'best.pt')==m['best'],tag)
        require(set(m['frames'])=={k for k in photos if k.startswith(m['profile']+'/')},tag)
        counts={c:Counter(tp=0,fp=0,fn=0) for c in m['totals']}
        for k,frame in m['frames'].items():
            r,path=photos[k]
            require(frame['image']==r['sha256'] and frame['truth']==r['gt'],k)
            remaining=dict(enumerate(r['gt']))
            misses=[]
            false=[]
            per={c:Counter(tp=0,fp=0,fn=0) for c in counts}
            for c,v,b in sorted(frame['detections'],key=lambda x:-x[1]):
                ov,j=max(((iou(b,t),i) for i,(n,t) in remaining.items() if n==c),default=(0,None))
                if ov>=.5:
                    del remaining[j]
                    per[c]['tp']+=1
                else:
                    false.append([c,v,max((iou(b,t),n) for n,t in r['gt'])])
                    per[c]['fp']+=1
            for i,(n,t) in remaining.items():
                per[n]['fn']+=1
                misses.append([n,i,max((iou(t,b) for c,v,b in frame['detections'] if n==c),default=0)])
            require(per==frame['counts'],k)
            for c in per: counts[c].update(per[c])
            if not misses and not false:continue
            issues.append(dict(tag=tag,key=k,missed=misses,false=false))
            if tag in focus:
                pic=Image.open(BytesIO(pinned(path,r['sha256']))).convert('RGB')
                draw=ImageDraw.Draw(pic)
                for c,b in r['gt']:draw.rectangle(b,outline='cyan',width=3)
                for c,v,b in frame['detections']:
                    draw.rectangle(b,outline='orange',width=2)
                    draw.text(b[:2],c+' %.2f'%v,fill='orange',stroke_width=1,stroke_fill='black')
                pic.thumbnail((315,230))
                tiles.append((pic,tag+' '+k.split('-')[-1]))
        require(counts==m['totals'],tag)
        totals[tag]={k:sum(v[k] for v in counts.values()) for k in ['tp','fp','fn']}
    sheet=Image.new('RGB',(960,255*((len(tiles)+2)//3)))
    for j,(pic,title) in enumerate(tiles):
        x,y=j%3*320,j//3*255
        sheet.paste(pic,(x,y))
        ImageDraw.Draw(sheet).text((x,y+231),title,fill='white')
    b=BytesIO()
    sheet.save(b,format='PNG')
    save(local/'review.png',b.getvalue())
    save(f,raw)
    save(out/'audit.json',canonical(dict(comparison=pin,totals=totals,issues=issues,review=sha(b.getvalue()))))
    print(len(issues),len(tiles),digest(out/'audit.json'))

if __name__=='__main__':build()
