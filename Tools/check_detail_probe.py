"""Re-score the 18-photo offline development run and render all error cases locally."""
from zipfile import ZipFile
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw
from io import BytesIO
import json
from indoor_hard import root,pinned,require,save,canonical,sha
from windows_statue_training_policy import digest
from score_six_boxes import iou

run='six-win-compare-detail18-20261219-2'
out=Path('Reports')/run
zooms={68925543:'92c54b98d1264eca9d0b875a2fd46f22d6635d1364c5afc4c50c869a83bdc091',
       36647819:'90580b443273e4f864bfc79c1465f0af17682e168a74b177d1bd99f09024d493',
       97856261:'89aec1c60e8fcad45054782d8d86f7291d597ea309d7b5c6821d6c349eb4fb49',
       53325357:'6529d2ed3b3133acbb35f613890e66c047d02fca873bb0bdc68766485f1ec9f2'}
def build():
    pin='f00fb1bbcdb8d5f6a6617962ff59bdbbd75b59efcf6e53744bd580c4071a78d0'
    f=out/'comparison.json'
    raw=pinned(f if f.exists() else root/'artifacts'/run/'report.json',pin)
    doc=json.loads(raw)
    resource=json.loads((out/'resources.json').read_text(encoding='utf-8-sig'))
    require(doc['status']=='COMPARED_DEVELOPMENT_ONLY' and not doc['accepted_for_deployment'] and
            resource['runId']==doc['run_id']==run and resource['exitCode']==0 and not resource['guardStop'],run)
    require(resource['runnerSha256']==doc['runner']==digest('Tools/detail_probe.py') and
            resource['launcherSha256']==digest('Tools/compare_six_bounded.ps1'),'workers')
    service=Path('object-detection-demo')
    for name,h in doc['inputs'].items():
        pinned((Path('Tools') if name=='score_six_boxes.py' else service)/name,h)
    for i,h in zooms.items():pinned(root/'sofa-detail-20261219'/f'read-{i}.jpg',h)
    with ZipFile(BytesIO(pinned(Path('Reports/sofa-detail-20261219/detail18-labels.zip'),doc['archive']))) as z:
        rows=json.loads(z.read('index.json'))['records']
    sheet=Image.new('RGB',(1000,2200),'#191919')
    issues=[]
    counts={}
    for idx,(tag,model) in enumerate(doc['models'].items()):
        if tag=='configured':
            require(digest(service/'yolov8n.pt')==model['best'],tag)
        else:
            job=root/'artifacts'/tag
            require(digest(job/'report.json')==model['trainingReport'] and digest(job/'best.pt')==model['best'],tag)
        items={r['key']:r for r in rows if r['profile']==model['profile']}
        require(items.keys()==model['frames'].keys(),tag)
        total=Counter()
        for key,frame in model['frames'].items():
            r=items[key]
            require(frame['truth']==r['gt'] and frame['image']==r['image'],key)
            remaining=dict(enumerate(r['gt']))
            hits=[]
            false=[]
            for n,c,b in sorted(frame['detections'],key=lambda d:-d[1]):
                choices=[(iou(b,v),j) for j,(label,v) in remaining.items() if label==n]
                ov,j=max(choices,default=(0,None))
                if ov>=.5:
                    del remaining[j]
                    hits.append([j,ov])
                else:
                    nearest=max((iou(b,v),i) for i,(_,v) in enumerate(r['gt']))
                    false.append([n,c,nearest])
            tally=Counter(tp=len(hits),fp=len(false),fn=len(remaining))
            require(all(sum(v[k] for v in frame['counts'].values())==tally[k] for k in tally),key)
            total.update(tally)
            if not remaining and not false:continue
            pic=Image.open(BytesIO(pinned(root/r['local'],r['image']))).convert('RGB')
            draw=ImageDraw.Draw(pic)
            for _,b in r['gt']:draw.rectangle(b,outline='cyan',width=3)
            for _,_,b in frame['detections']:draw.rectangle(b,outline='orange',width=2)
            pic.thumbnail((248,240))
            x,y=len(issues)%4*250,len(issues)//4*270
            sheet.paste(pic,(x,y))
            ImageDraw.Draw(sheet).text((x+2,y+242),f'{idx}   {key}   FP{len(false)} FN{len(remaining)}',fill='white')
            issues.append(dict(tag=tag,key=key,hits=hits,unmatched=false,missed=list(remaining)))
        counts[tag]=dict(total)
    require(len(counts)==6 and 0<len(issues)<=32,'coverage')
    buf=BytesIO()
    sheet.crop((0,0,1000,270*((len(issues)+3)//4))).save(buf,format='PNG')
    save(root/'artifacts'/run/'review.png',buf.getvalue())
    save(f,raw)
    save(out/'audit.json',canonical(dict(comparison=pin,counts=counts,issues=issues,
         zooms={str(k):v for k,v in zooms.items()},review=sha(buf.getvalue()))))
    print(counts,len(issues),digest(out/'audit.json'))
if __name__=='__main__':build()
