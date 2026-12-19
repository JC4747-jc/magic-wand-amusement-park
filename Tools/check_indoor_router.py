"""Re-score held indoor replies without fitting or altering the original review."""
from indoor_router import inputs,models,ROOT,digest,pin,pins
from indoor_hard import root,require,canonical,save,sha,Image,ImageDraw,BytesIO,Path,json,pinned
from materialize_six_candidates import CLASSES,verify,template
from score_six_boxes import score
from collections import Counter
from zipfile import ZipFile,ZipInfo
import math,re
from review_distance import intake
import sys
out=Path('Reports/indoor-router-20261219')
name='six-win-compare-seat-indoor-20261219-1'
artifacts=root/'artifacts'
patches={
 'room/commons-41713321':('chair',[255,70,277,126],'柜前细木椅背在前一把宽椅背右侧，单独可见两根立柱和一条横档。'),
 'plant/commons-104812612':('PottedPlant',[183,277,228,344],'小盆栽下方的深色方盆延伸到地面。右下被前景遮挡。')}
def corrected(rows):
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for r in rows:
            p=r['profile']
            k=r['key']
            w,h=r['size']
            if k in patches:
                c,b,_=patches[k]
                if p=='room':
                    require(len(r['gt'])==7,k)
                    r['gt'].insert(-1,[c,b])
                else:
                    require(r['gt'][1]==[c,[183,277,228,309]],k)
                    r['gt'][1]=[c,b]
            lines=[]
            for c,(x,y,X,Y) in r['gt']:
                lines.append(f'{CLASSES[p].index(c)} {(x+X)/(2*w):.17g} {(y+Y)/(2*h):.17g} {(X-x)/w:.17g} {(Y-y)/h:.17g}')
            raw=('\n'.join(lines)+'\n').encode()
            verify(raw,r)
            require((sha(raw)!=r['label'])==(k in patches),k)
            r['label']=sha(raw)
            z.writestr(ZipInfo(k.replace('/','/labels/')+'.txt'),raw)
    return buf.getvalue()

def build():
    report=json.loads((artifacts/name/'report.json').read_bytes())
    resources=json.loads((Path('Reports')/name/'resources.json').read_text('utf-8-sig'))
    require(resources['runId']==report['run_id']==name and not resources['guardStop'] and resources['exitCode']==0,'guard')
    require(report['status']=='COMPARED_DEVELOPMENT_ONLY' and not report['accepted_for_deployment'] and report['binding']==pin and report['comparisons']==pins,'run')
    require(report['runner']==resources['runnerSha256']==digest(Path('Tools/local_seat_replay.py')) and
            resources['launcherSha256']==digest(Path('Tools/local_seat_replay.ps1')) and
            report['helper']==digest(Path('Tools/indoor_router.py')),'code')
    service=ROOT/'object-detection-demo'
    for f,h in report['inputs'].items():
        require(digest((Path('Tools') if f=='score_six_boxes.py' else service)/f)==h,f)
    base=root/'indoor-hard-review.html'
    pinned(base,'952634b9e381071e30470a2f08ebf4cc7c3495d08f19d32f1a5cf08353e6d5bf')
    head,d,tail=template(base)
    require(d['pin']==pin and len(d['rows'])==9,'page')
    raw=corrected(d['rows'])
    records={r['group']:r for r in inputs()}
    queue={r['key']:r for r in d['rows']}
    replay={}
    scores={}
    for p in ['room','plant']:
        results=scores[p]={}
        for tag,path,h in models(p,artifacts,service/'scene_profiles.json'):
            require(digest(path)==h,tag)
            for limit in ([8,32] if p=='room' else [8]):
                mode=tag+('-32' if limit==32 else '')
                batch=report['profiles'][p][mode]
                require(batch['best']==h and batch['limit']==limit and set(batch['frames'])=={k for k,s in records.items() if p in s['targets']},mode)
                total=Counter()
                classes={c:Counter() for c in CLASSES[p]}
                frames={}
                for k,f in batch['frames'].items():
                    s=records[k]
                    old=s['targets'][p]
                    key=p+'/'+k
                    r=queue[key]
                    require(f['image']==r['image']==digest(Path(s['source']['path'])) and f['label']==old['label'],key)
                    det=f['pred']
                    require(len(det)<=limit and all(n in classes and .399<=v<=1 and all(map(math.isfinite,b)) for n,v,b in det),key)
                    require(score(CLASSES[p],old['gt'],det)==f['counts'],key)
                    counts=frames[k]=score(CLASSES[p],r['gt'],det)
                    if tag in ('configured','candidate'):
                        replay.setdefault(key,{})[mode]=det
                    for c,t in counts.items():
                        classes[c].update(t)
                        total.update(t)
                require(total['tp']+total['fn']==(46 if p=='room' else 4),mode)
                results[mode]=dict(total=total,classes=classes,frames=frames)
                print(p,mode,dict(total))
    d['pin']=sha(canonical([pin,sha(raw),report['inputs'],replay]))
    for k,(_,_,note) in patches.items():d['notes'][k]['text']=note
    head=head.replace('室内增量 · 9 条','室内修订版 · 9 条')
    head=head.replace('<option value="raw">默认预测 · 0.399</option>',
        '<option value="configured">当前配置</option><option value="candidate">开发权重</option><option value="candidate-32">家具 · 上限 32</option>')
    tail=tail.replace('const replay={};','const replay='+json.dumps(replay)+';')
    tail=tail.replace('const info=replay[r?.key];',"const info=replay[r?.key];layer.options[3].disabled=!info?.['candidate-32'];")
    tail=tail.replace('indoor-hard-review.json','indoor-revised-review.json')
    page=(head+'const data='+json.dumps(d,ensure_ascii=False).replace('<','\\u003c')+tail).encode()
    save(root/'indoor-revised-review.html',page)
    save(out/'labels.zip',raw)
    save(out/'replies.json',canonical(report))
    save(out/'results.json',canonical(dict(source=pin,patches=patches,labels=sha(raw),page=sha(page),version=d['pin'],
        scores=scores,approved=False,seconds=resources['seconds'],sampleFreeGiB=min(t['freeRAMGiB'] for t in resources['samples']))))
    return d
if __name__=='__main__': print(intake(build(),list(map(Path,sys.argv[1:]))))
