"""Audit table positives and controls separately from the pooled diagnostics."""
from check_room33 import pins,build,pool,Path,json,pinned,save,canonical,require
from score_six_boxes import iou
from collections import Counter
from zipfile import ZipFile

run='six-win-compare-table9-20261219-1'
pin='b8aebfd394d0ee71731a557c5056351dab47abf6ac0398b2c3a07527a01b0290'
out=Path('Reports')/run

def main():
    build(run,pin,table=True)
    pool(pins|{run:pin},out,'Reports/table-pair-20261219/supplement52.zip',[8,17,8,9],77,3)
    summarize(pins|{run:pin},out,'Reports/table-pair-20261219/supplement52.zip',49)

def summarize(sources,out,archive,chair_count):
    tables={}
    chairs={}
    with ZipFile(archive) as z:
        sizes={r['image']:r['size'] for r in json.loads(z.read('index.json'))['records']}
    for d,h in sources.items():
        job=json.loads(pinned(Path('Reports')/d/'comparison.json',h))
        for tag,model in job['models'].items():
            if model['profile']!='room':continue
            rows=tables.setdefault(tag,{})
            for key,f in model['frames'].items():
                w,h=sizes[f['image']]
                gt={i:b for i,(n,b) in enumerate(f['truth']) if n=='chair'}
                pending=set(gt)
                for n,c,b in sorted(f['detections'],key=lambda t:-t[1]):
                    if n!='chair':continue
                    ov,j=max(((iou(b,gt[i]),i) for i in pending),default=(0,None))
                    if ov>=.5:pending.remove(j)
                require(len(pending)==f['counts']['chair']['fn'],key)
                for i,(x,y,X,Y) in gt.items():
                    small=(X-x)*(Y-y)<.04*w*h
                    edge=min(x,y,w-X,h-Y)<=2
                    chairs.setdefault(tag,[]).append(dict(key=key,index=i,small=small,edge=edge,
                        dense=key in ('78836084','commons-78836084'),miss=i in pending))
                positive=any(n=='dining table' for n,_ in f['truth'])
                if positive or not f['truth'] or f['counts']['dining table']['fp']:
                    require(key not in rows,key)
                    rows[key]=dict(positive=positive,control=not f['truth'],counts=f['counts']['dining table'],
                                   predictions=f['detections'])
    require(len(tables)==4,'room models')
    for tag,rows in tables.items():
        require(sum(r['positive'] for r in rows.values())==2 and sum(r['control'] for r in rows.values())==3,tag)
        print(tag,[(k,[n for n,c,b in r['predictions']]) for k,r in rows.items() if r['positive'] or r['control']])
    save(out/'tables.json',canonical(tables))
    for tag,items in chairs.items():
        require(len(items)==chair_count,tag)
        print(tag,Counter((r['small'],r['edge'],r['miss']) for r in items if not r['dense']),
              'dense',sum(r['miss'] for r in items if r['dense']))
    save(out/'chairs.json',canonical(chairs))
    return chairs

if __name__=='__main__':main()

