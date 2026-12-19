"""Audit held development rows without loading models or publishing images."""
from review_seat import build,PAGE,OUT,canonical,require,save,digest,pinned,Path,json,ROOT
from score_six_boxes import iou
from urllib.parse import urlsplit
from urllib.request import url2pathname
from PIL import Image,ImageDraw
import io

run='six-win-compare-seat-20261219-1'
dst=Path('Reports')/run
pin='19d45086ce062430e9035bc17d63a874dd96d2a9cf6cf15122f94b6d60a376d5'
raw=pinned(dst/'comparison.json' if (dst/'comparison.json').exists() else ROOT/'artifacts'/run/'report.json',pin)
b=json.loads(raw)
g=json.loads((dst/'resources.json').read_text(encoding='utf-8-sig'))
require(g['exitCode']==0 and not g['guardStop'] and g['samples'] and g['runId']==run==b['run_id'],'guard')
require(g['runnerSha256']==b['runner'] and g['launcherSha256']=='ac6ef120d8dee1f9c478adb4ecd62c553d1f0f3f601e13b643bbfab568142aa1','launcher')
require(b['status']=='COMPARED_DEVELOPMENT_ONLY' and b['accepted_for_deployment'] is False,'scope')
for name,h in b['inputs'].items():
    pinned(Path('Tools' if name=='score_six_boxes.py' else 'object-detection-demo')/name,h)
pinned(Path('Tools/windows_statue_training_policy.py'),b['policy'])
data,page,doc=build()
require(pinned(PAGE,b['page'])==page and pinned(OUT/'groups.json',b['groups'])==canonical(doc),'review')
rows={r['key']:r for r in data['rows'][713:]}
require(len(rows)==8 and len({r['group'] for r in rows.values()})==6,'groups')
totals={}
detail={}
grid=Image.new('RGB',(840,8*270),'#131b22')
draw=ImageDraw.Draw(grid)
for col,mode in enumerate(('baseline','candidate')):
    frames=[f for p in b['profiles'].values() for f in p[mode]]
    require(len(frames)==8 and {f['key'] for f in frames}==set(rows),mode)
    for j,f in enumerate(frames):
        key=f['key']
        r=rows[key]
        require(r['split']=='held' and all(f[k]==r[k] for k in ('group','image','gt','label')),key)
        profile,code=key.split('/')
        bucket='seats' if profile=='room' else 'distant' if r['paired'] else 'cropped'
        x,y=420*col,270*j
        draw.text((x+5,y+3),mode+' '+key+' '+f['status'].split(':')[0])
        im=Image.open(io.BytesIO(pinned(Path(url2pathname(urlsplit(r['url']).path)),r['image']))).convert('RGB')
        w,h=im.size
        im.thumbnail((415,245))
        grid.paste(im,(x,y+21))
        def rectangle(box,color,name):
            a,c,e,t=box
            coords=(x+a*im.width/w,y+21+c*im.height/h,x+e*im.width/w,y+21+t*im.height/h)
            draw.rectangle(coords,outline=color,width=2)
            if name:draw.text(coords[:2],name,fill=color,stroke_width=1,stroke_fill='black')
        gt=f['gt']
        for c,box in gt:rectangle(box,'cyan','')
        require(f['status']=='OK',key)
        counts={c:dict(tp=0,fp=0,fn=0) for c in f['counts']}
        free=set(range(len(gt)))
        events=[]
        for c,s,box in sorted(f['pred'],key=lambda p:-p[1]):
            rectangle(box,'orange',c+' %.2f'%s)
            best,i=max(((iou(box,gt[i][1]),i) for i in free if gt[i][0]==c),default=(0,None))
            if best>=.5:
                free.remove(i)
                kind='match'
                counts[c]['tp']+=1
            else:
                counts[c]['fp']+=1
                best,i=max((iou(box,t),i) for i,(_,t) in enumerate(gt))
                kind='low_overlap' if best<.5 else 'duplicate' if gt[i][0]==c else 'wrong_class'
            events.append([c,kind,i,round(best,4)])
        for i in free:counts[gt[i][0]]['fn']+=1
        require(counts==f['counts'],key)
        detail[mode+'/'+key]=dict(events=events,missed=sorted(free))
        total=totals.setdefault(bucket,{}).setdefault(mode,dict(tp=0,fp=0,fn=0))
        for k in total:total[k]+=sum(v[k] for v in counts.values())
buf=io.BytesIO()
grid.save(buf,'JPEG',quality=92)
qa=ROOT/'seat-replay-qa.jpg'
save(qa,buf.getvalue())
save(dst/'comparison.json',raw)
save(dst/'score.json',canonical(dict(source=pin,development_only=True,qa=digest(qa),totals=totals,detail=detail)))
print(totals)
print(min(v['freeRAMGiB'] for v in g['samples']),max(v['ownedTreeRSSMiB'] for v in g['samples']))
for key,v in detail.items():print(key,v['missed'],[x[:3] for x in v['events'] if x[1]!='match'])


