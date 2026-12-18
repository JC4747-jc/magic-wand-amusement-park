"""Trace unmatched training objects and predictions. Local contact sheets only."""
import hashlib, io, json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageDraw, ImageOps
from score_six_boxes import iou

if not __debug__:
    raise RuntimeError('Assertions required')

def trace(row):
    gt = row['gt']
    free = set(range(len(gt)))
    extra = []
    for c,conf,b in sorted(row['pred'], key=lambda x:-x[1]):
        v,j = max(((iou(b,gt[t][1]),t) for t in free if gt[t][0]==c),default=(0,None))
        if v>=.5:
            free.remove(j)
        else:
            extra.append((c,conf,b))
    missed = []
    for j in sorted(free):
        c,b = gt[j]
        overlap,kind,confidence = max(((iou(b,box),label,prob) for label,prob,box in row['pred']),default=(0,None,None))
        reason = ('opposite' if overlap>=.5 and kind!=c else 'shared' if overlap>=.5
                  else 'partial' if overlap>=.1 else 'absent')
        missed.append(dict(index=j,cls=c,reason=reason,nearest=kind,iou=overlap,confidence=confidence))
    for c,n in row['counts'].items():
        assert n['fn']==sum(x['cls']==c for x in missed)
        assert n['fp']==sum(label==c for label,_,_ in extra)
        assert n['tp']+n['fn']==sum(label==c for label,_ in gt)
    return dict(missed=missed,extra=extra)

def main():
    src = Path('Reports/six-win-compare-petpair-20261218-1/comparison.json')
    audit = Path('Reports/pet-scope-20261218/audit.json')
    archive = Path('.codex-tmp/yolo-training/six-dev-650-r2-20261218.zip')
    with archive.open('rb') as f:
        hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,audit)]
        h = hashlib.sha256()
        for buf in iter(lambda:f.read(1048576),b''):
            h.update(buf)
        hashes.append(h.hexdigest())
    assert hashes==['8806ccd32456e7d76f7d74bb3154b6f24a44be344f0c25a116e2615d12dbfb19',
                    'ffd48d1ecc0ac127af52214889634a2c5c455088231ddd18408b8dad9dd6a2ca',
                    '50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be']
    a=json.loads(src.read_bytes())
    records=json.loads(audit.read_bytes())['records']
    modes=['baseline','candidate']
    results=[]
    out=Path('.codex-tmp/pet-train-errors')
    out.mkdir(exist_ok=True)
    with ZipFile(archive) as z:
        keys=sorted(k for k in z.namelist() if k.startswith('pet/train/images/'))
        assert len(keys)==104 and sum(r['split']=='train' for r in records)==104
        for i,k in enumerate(keys):
            raw=z.read(k)
            label=z.read(k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt')
            r=records[i]
            assert r['split']=='train' and r['image']==hashlib.sha256(raw).hexdigest()
            assert r['label']==hashlib.sha256(label).hexdigest()
            entry=dict(id=i,key=r['key'],image=r['image'],label=r['label'],boxes=r['boxes'])
            for m in modes:
                row=a[m]['rows'][i]
                assert row['split']=='train' and row['image']==r['image']
                assert [[c,*map(round,b)] for c,b in row['gt']]==r['boxes']
                entry[m]=trace(row)
            if not any(entry[m]['missed'] or entry[m]['extra'] for m in modes):
                continue
            page_id,pos=divmod(len(results),9)
            if not pos:
                page=Image.new('RGB',(1110,912),'#181b24')
            results.append(entry)
            im=Image.open(io.BytesIO(raw)).convert('RGB')
            w,h=im.size
            tile=ImageOps.contain(im,(366,276))
            draw=ImageDraw.Draw(tile)
            for j,(c,x,y,u,v) in enumerate(r['boxes']):
                box=[round(x*tile.width/w),round(y*tile.height/h),round(u*tile.width/w)-1,round(v*tile.height/h)-1]
                draw.rectangle(box,outline='#ff4884' if c=='Cat' else '#44ffab',width=2)
                draw.text(box[:2],str(j),stroke_width=1,stroke_fill='black')
            x,y=pos%3*370,pos//3*304
            page.paste(tile,(x+(370-tile.width)//2,y+22))
            desc=' '.join(m[0]+':'+','.join(str(t['index'])+t['reason'][0] for t in entry[m]['missed'])+' +'+str(len(entry[m]['extra'])) for m in modes)
            ImageDraw.Draw(page).text((x+3,y+3),str(i)+' '+desc)
            if pos==8:
                page.save(out/f'{page_id}.jpg',quality=95)
        if pos!=8:
            page.crop((0,0,1110,(pos//3+1)*304)).save(out/f'{page_id}.jpg',quality=95)
    summary={m:dict(Counter(t['cls']+'_'+t['reason'] for e in results for t in e[m]['missed'])) for m in modes}
    print(len(results),summary)
    (out/'errors.json').write_text(json.dumps(dict(inputs=hashes,summary=summary,errors=results),indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
