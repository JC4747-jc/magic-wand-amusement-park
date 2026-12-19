"""Audit two confidence endpoints and evaluate intermediate cuts on the same detections."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageDraw
from launch_cut61 import launcher
from six802 import target,reports,cache,decode,pinned,canonical,save,require,sha
from windows_statue_training_policy import digest
from score_six_boxes import iou,score

pin='1586dda968951d00f94c84a729bfbf56d336f9b368fc97ccfd2bb5b3e47cad36'
cuts=(.399,.30,.25,.20,.15,.10)

def audit(high=False):
    run='six-win-compare-cut960-20261219-r1' if high else 'six-win-compare-cut61-20261219-r1'
    out=reports/run
    local=cache/'artifacts'/run
    expected='0093cb1d877e2b4244f0c09b86bcfec24a58147133e9204b1a9d9834f2632040' if high else pin
    f=out/'comparison.json'
    raw=pinned(f if f.exists() else local/'report.json',expected)
    d=json.loads(raw)
    res=json.loads((out/'resources.json').read_bytes())
    require(res['exitCode']==0 and not res['guardStop'] and res['samples'] and
            res['runId']==d['run_id']==run and d['status']=='COMPARED_DEVELOPMENT_ONLY'
            and not d['accepted_for_deployment'],'status')
    if high:
        from launch_cut960 import sources
        worker,script=sources().values()
    else:
        worker,script=Path('Tools/probe_cut61.py').read_bytes(),launcher()
    require(res['launcherSha256']==sha(script) and res['runnerSha256']==d['runner']==sha(worker),'launcher')
    baseline=json.loads(pinned(reports/'six-win-compare-added16-20261219-r1/comparison.json',d['baseline']))
    require(d['inputs']==baseline['inputs'] and d['settings']==dict(baseline['settings'],imgsz=960 if high else 640) and
            d['confidence_floor']==.1 and d['settings']['conf']==.399,'settings')
    for name,h in d['inputs'].items():
        pinned(Path('Tools' if name=='score_six_boxes.py' else 'object-detection-demo')/name,h)
    records=json.loads(pinned(reports/'six802-20261219/manifest.json',d['archive']))['records']
    data={r['key']:r for j,r in enumerate(records) if (j>=786 or r['side']=='valid') and r['key'].split('/')[0] in ('room','statue')}
    require(len(data)==61 and d['models'].keys()==baseline['models'].keys(),'coverage')
    results={}
    review=[]
    n=0
    for tag,m in d['models'].items():
        prior=baseline['models'][tag]
        p=m['profile']
        require(m['best']==prior['best'] and set(m['frames'])=={k for k in data if k.startswith(p+'/')},tag)
        model=Path('object-detection-demo/yolov8n.pt') if tag=='configured' else local.parent/tag/'best.pt'
        require(digest(model)==m['best'],tag)
        summary={}
        for k,r in m['frames'].items():
            n+=1
            item=data[k]
            split='valid' if item['side']=='valid' else 'added'
            require(r['split']==split and r['image']==item['image'],k)
            path=target.parent/item['path']
            image=pinned(path,item['image'])
            with Image.open(BytesIO(image)) as im:
                size=im.size
            label=pinned(path.parent.parent/'labels'/(path.stem+'.txt'),item['label'])
            for (name,*coords),(c,b) in zip(decode(label,p,size),r['truth'],strict=True):
                require(name==c and max(abs(a-z) for a,z in zip(coords,b))<1e-5,k)
            if not high and split=='added':require(r['standard']==prior['frames'][k]['detections'],k)
            pred=r['detections']
            require([a for a in pred if a[1]>=.399]==r['standard'],k)
            require(score(m['totals'],r['truth'],pred)==r['counts'],k)
            for cut in cuts:
                selected=[a for a in pred if a[1]>=cut]
                counts=score(m['totals'],r['truth'],selected)
                table=summary.setdefault(split,{}).setdefault(str(cut),{c:Counter() for c in counts})
                for c,v in counts.items():table[c].update(v)
            chair=tag=='configured' and any(c=='chair' and .2<=v<.399 for c,v,b in pred)
            beast=tag=='statue-win-pose-20261218' and k in ('statue/commons-49622869','statue/commons-37813549')
            if not high and (chair or beast):
                im=Image.open(BytesIO(image)).convert('RGB')
                draw=ImageDraw.Draw(im)
                for c,b in r['truth']:draw.rectangle(b,outline='cyan',width=3)
                for c,v,b in pred:
                    if (chair and c=='chair' and .2<=v<.399) or (beast and c=='BronzeBeast'):
                        draw.rectangle(b,outline='orange',width=2)
                        draw.text(b[:2],format(v,'.3f'),fill='orange',stroke_width=1,stroke_fill='black')
                im.thumbnail((360,285))
                review.append((split+' '+k,im))
        results[tag]=summary
    if high:
        require(n==465,'comparisons')
        save(f,raw)
        save(out/'scores.json',canonical(dict(comparison=expected,endpoint_matches=n,results=results)))
        print(digest(out/'scores.json'))
        return
    require(n==465 and len(review)==8,'comparisons')
    sheet=Image.new('RGB',(1080,930))
    for j,(k,pic) in enumerate(review):
        x,y=j%3*360,j//3*310
        sheet.paste(pic,(x,y))
        ImageDraw.Draw(sheet).text((x,y+286),k,fill='white')
    buf=BytesIO()
    sheet.save(buf,format='PNG')
    save(local/'review.png',buf.getvalue())
    save(f,raw)
    save(out/'scores.json',canonical(dict(comparison=pin,review=sha(buf.getvalue()),endpoint_matches=n,results=results)))
    print(digest(out/'scores.json'))

if __name__=='__main__':
    audit()
    audit(True)
