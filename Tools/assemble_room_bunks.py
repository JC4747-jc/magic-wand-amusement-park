"""Assemble room only. Keep all R2 validation bytes and no diagnostic photos."""
from assemble_six_r2 import DST,ROOT,Path,ZipFile,ZipInfo,CLASSES,json,Image,BytesIO,Counter,lab,parse,digest,sha,require
from prepare_room_bunks import SRC,ARCHIVE,OUT,save

def main():
    require(digest(OUT)=='bab188b4750b998db687a07568eabb95d7648860e6ba83cc7535a000e393010e','checks')
    check=json.loads(OUT.read_bytes())
    require((digest(DST),digest(ARCHIVE),digest(SRC))==(check['parent'],check['archive'],check['manifest']),'sources')
    names=CLASSES['room']
    rows={'room/train/images/bunks-'+str(r['id'])+'.jpg':r for r in json.loads(SRC.read_bytes())['records']}
    files={}
    summary={'train':Counter(),'valid':Counter()}
    with ZipFile(DST) as base,ZipFile(ARCHIVE) as delta:
        for k in base.namelist():
            if k.startswith('room/'):files[k]=base.read(k)
        for k in rows:
            for key in (k,lab(k)):
                require(key not in files,key)
                files[key]=delta.read(key)
    keys={k for k in files if '/images/' in k}
    require(len(keys)==102 and set(files)==keys|set(map(lab,keys))|{'room/data.yaml'},'membership')
    valid={}
    for k in sorted(keys):
        _,split,_,name=k.split('/')
        im=Image.open(BytesIO(files[k]))
        im.load()
        boxes=parse(files[lab(k)],names,im.size)
        if k in rows:
            require(sha(files[k])==rows[k]['sha256'] and boxes==[[names[c],xy] for c,*xy in rows[k]['boxes']],k)
        if split=='valid':
            valid[k]=[sha(files[k]),sha(files[lab(k)])]
        stats=summary[split]
        stats.update(images=1,boxes=len(boxes),empty=int(not boxes))
        stats.update(c for c,xy in boxes)
    require([summary[s]['images'] for s in ('train','valid')]==[77,25],'split')
    require([summary[s]['boxes'] for s in ('train','valid')]==[189,52],'annotations')
    dst=ROOT/'room-dev-bunks-20261218.zip'
    data=BytesIO()
    with ZipFile(data,'w') as z:
        for k in sorted(files):
            info=ZipInfo(k)
            info.create_system=0
            z.writestr(info,files[k])
    save(dst,data.getvalue())
    with ZipFile(dst) as z,ZipFile(DST) as base:
        require(len(z.namelist())==205 and all(z.read(k)==b for k,b in files.items()),'readback')
        require(all(z.read(k)==base.read(k) for k in base.namelist() if k.startswith('room/')),'R2 drift')
    report=dict(parent=digest(DST),delta=digest(ARCHIVE),archive=digest(dst),counts=summary,
                valid_pairs=valid,training_approved=False,independent_review=False)
    save(OUT.with_name('assembled.json'),json.dumps(report,indent=2,sort_keys=True).encode()+b'\n')
    print(report['archive'],summary)

if __name__=='__main__':
    main()
