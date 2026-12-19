"""Re-score the 17-photo offline development run and render all error cases locally."""
from zipfile import ZipFile
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw
from io import BytesIO
import json
from indoor_hard import root,pinned,require,save,canonical,sha
from windows_statue_training_policy import digest
from score_six_boxes import iou

run='six-win-compare-seats17-20261219-1'
out=Path('Reports')/run
zooms={}
def build(run=run,pin='569999ad6f08c38523c5bd02e61253cf9ec6ed120fc908a402daa7ab1a25ea8d',native=False,wood=False,table=False,edge=False):
    out=Path('Reports')/run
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
    if edge:
        require(not (native or wood or table) and doc['archive']=='f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152','archive')
        archive=Path('Reports/edge-chair-20261219/supplement63.zip')
    elif table:
        require(not native and not wood and doc['archive']=='fa754ecd1343b44c70ce3d7d905390a1bc1e1bb9610099d17a158f6c3139f650','archive')
        archive=Path('Reports/table-pair-20261219/supplement52.zip')
    elif wood:
        require(not native and doc['archive']=='36f8c1e1b178448c0fea08b4025cd332d722ea4026e566f8dda82fc54703ffc7','archive')
        archive=Path('Reports/wood-20261219/supplement43.zip')
    else:
        require(doc['archive']=='988d7c3b9edabb501e17de10f98c8cf66b67c308bcfe421d766dbdf2fec39634','archive')
        archive=Path('Reports/lounge-20261219/seats17.zip')
    with ZipFile(BytesIO(pinned(archive,doc['archive']))) as z:
        rows=json.loads(z.read('index.json'))['records']
    if edge:
        rows=[r for r in rows if r['local'].startswith('edge-chair-20261219/')]
        require(len(rows)==11 and sum(len(r['gt']) for r in rows)==13,'edge')
    if table:
        rows=[r for r in rows if r['local'].startswith('table-pair-20261219/')]
        require(len(rows)==9 and sum(not r['gt'] for r in rows)==2,'table')
    if wood:
        rows=[r for r in rows if r['local'].startswith('wood-20261219/')]
        require(len(rows)==8 and sum(not r['gt'] for r in rows)==1,'wood')
    if native:
        rows=json.loads(pinned(Path('Reports/lounge-20261219/native960.json'),doc['native']))['records']
    sheet=Image.new('RGB',(1000,4600),'#191919')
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
                    nearest=max(((iou(b,v),i) for i,(_,v) in enumerate(r['gt'])),default=None)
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
        require(all(sum(v[k] for v in model['totals'].values())==total[k] for k in total),tag)
        counts[tag]=dict(total)
        for group in (('edge',) if edge else ('table',) if table else ('wood',) if wood else ('78836084','office','lounge')):
            keys=[k for k,r in items.items() if (k if k=='78836084' else r['local'].split('-')[0])==group]
            print(idx,group,len(keys),[sum(v[m] for k in keys for v in model['frames'][k]['counts'].values()) for m in ('tp','fp','fn')])
    require(len(counts)==4 and 0<len(issues)<=68,'coverage')
    buf=BytesIO()
    sheet.crop((0,0,1000,270*((len(issues)+3)//4))).save(buf,format='PNG')
    save(root/'artifacts'/run/'review.png',buf.getvalue())
    save(f,raw)
    save(out/'audit.json',canonical(dict(comparison=pin,counts=counts,issues=issues,
         zooms={str(k):v for k,v in zooms.items()},review=sha(buf.getvalue()))))
    print(counts,len(issues),digest(out/'audit.json'))
if __name__=='__main__':build()


