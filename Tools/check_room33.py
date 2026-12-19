"""Pool matching 640 runs by image digest. No fresh inference or blind records."""
from check_seats17 import build,Path,json,pinned,require,save,canonical,ZipFile,root,Counter
from score_six_boxes import score
from hashlib import sha256
pins={
    'six-win-compare-detail18-20261219-2':'f00fb1bbcdb8d5f6a6617962ff59bdbbd75b59efcf6e53744bd580c4071a78d0',
    'six-win-compare-seats17-20261219-1':'569999ad6f08c38523c5bd02e61253cf9ec6ed120fc908a402daa7ab1a25ea8d',
    'six-win-compare-wood8-20261219-1':'2bfeba9a35bb7204023125e7088a6d19e3f776b2dc668dccaf4deeca64b55a47'}
run=list(pins)[-1]
out=Path('Reports')/run

def main():
    build(run,pins[run],wood=True)
    pool(pins,out,'Reports/wood-20261219/supplement43.zip',[8,17,8],62,1)

def pool(pins,out,archive,batch_sizes,boxes,controls):
    docs=[json.loads(pinned(Path('Reports')/d/'comparison.json',h)) for d,h in pins.items()]
    ref=docs[-1]
    require(ref['archive']==sha256(Path(archive).read_bytes()).hexdigest(),'archive')
    with ZipFile(archive) as z:
        doc=json.loads(z.read('index.json'))
    rows={r['image']:r for r in doc['records'] if r['profile']=='room'}
    names=doc['classes']['room']
    require(len(rows)==sum(batch_sizes) and sum(len(r['gt']) for r in rows.values())==boxes,'coverage')
    require(ref['settings']['imgsz']==640 and len(ref['models'])==4,'setup')
    for h,r in rows.items():pinned(root/r['local'],h)
    results={}
    for tag,m in ref['models'].items():
        totals={n:Counter() for n in names}
        subsets={}
        used=set()
        control_frames=[]
        for d,job,count in zip(pins,docs,batch_sizes,strict=True):
            require(job['run_id']==d and job['status']=='COMPARED_DEVELOPMENT_ONLY' and not job['accepted_for_deployment'],d)
            require(all(job[k]==ref[k] for k in ('inputs','settings','torch','ultralytics')),d)
            old=job['models'][tag]
            require(all(old[k]==m[k] for k in ('best','profile','trainingReport')) and len(old['frames'])==count,tag)
            by_class={n:Counter() for n in names}
            for key,f in old['frames'].items():
                h=f['image']
                r=rows[h]
                require(h not in used and key in (r['key'],r['key'].removeprefix('commons-')) and f['truth']==r['gt'],key)
                used.add(h)
                if not r['gt']:control_frames.append(len(f['detections']))
                c=score(names,r['gt'],f['detections'])
                require(c==f['counts'],key)
                section='dense' if r['key']=='commons-78836084' else 'control' if not r['gt'] else 'other'
                for n in names:
                    by_class[n].update(c[n])
                    totals[n].update(c[n])
                    subsets.setdefault(section,Counter()).update(c[n])
            require(by_class==old['totals'],tag)
        require(used==rows.keys(),tag)
        total=Counter()
        for c in totals.values():total.update(c)
        require(total['tp']+total['fn']==boxes and len(control_frames)==controls and subsets['control']['fp']==sum(control_frames),tag)
        results[tag]=dict(weights=m['best'],classes=totals,groups=subsets,total=total)
        print(tag,dict(total),[list(v.values()) for v in totals.values()],dict(subsets['other']))
    save(out/'pooled.json',canonical(dict(sources=pins,development_only=True,images=len(rows),models=results)))
if __name__=='__main__':main()
