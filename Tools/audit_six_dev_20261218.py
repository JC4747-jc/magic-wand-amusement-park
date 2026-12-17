"""Verify six-profile development splits without reading any test photos."""
from lock_six_test_20261218 import aliases,sha,check,perceptual,Path,ZipFile,Image,ImageOps,io,json,Counter,hashlib
DEV=Path('.codex-tmp/yolo-training/six-dev-20261218.zip')
PIN='7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa'
INDEX=Path('Reports/six-active-20261218/index.json')
def audit():
    with DEV.open('rb') as stream:
        check(hashlib.file_digest(stream,'sha256').hexdigest()==PIN,'development archive changed')
    check(sha(INDEX.read_bytes())=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740','index')
    profiles={}; catalog={}; seen={}; collisions=[]; sig=[]; hits=[]
    with ZipFile(DEV) as z:
        for r in json.loads(INDEX.read_bytes())['records']:
            split=r['split']
            if split=='test':continue
            p=r['profile'];key=r['id']
            check(split in ('train','valid'),split)
            names=json.loads(z.read(p+'/data.yaml').split(b'names: ')[1])
            raw=z.read(r['image']); label=z.read(r['label'])
            check(sha(raw)==r['image_sha256'] and sha(label)==r['label_sha256'],key)
            stats=profiles.setdefault(p,{}).setdefault(split,dict(images=0,negative=0,boxes=Counter(),groups=set()))
            stats['images']+=1;stats['negative']+=int(not label.strip())
            classes=[]
            for line in label.splitlines():
                c,x,y,w,h=map(float,line.split())
                check(c.is_integer() and 0<=c<len(names) and 0<w<=1 and 0<h<=1 and w/2-1e-6<=x<=1-w/2+1e-6 and h/2-1e-6<=y<=1-h/2+1e-6,key)
                classes.append(names[int(c)])
            check(classes==r['classes'],key)
            stats['boxes'].update(classes)
            meta={}
            if r.get('batch'):
                batch=r['batch']
                if batch not in catalog:
                    path,=Path('TrainingData').glob(batch+'-2026121?.json')
                    catalog[batch]=json.loads(path.read_bytes())['records']
                matches=[m for m in catalog[batch] if key in (m.get('key'),m.get('image_id'))]
                if matches:meta,=matches
                else:
                    check(batch=='plant-near' and key in ('3f26f78e96430d20','133667cd04b760e7'),key)
                    with ZipFile(DEV.with_name('six-active-20261218.zip')) as src:
                        lines=src.read('plant/sources/plant-near-ATTRIBUTION.txt').decode().splitlines()
                    parts=next(s for s in lines if s.startswith(key+' | ')).split(' | ')
                    meta=dict(author=parts[-3],source_page=parts[-2])
            tokens=aliases(r,meta);check(tokens,key)
            stats['groups'].update(tokens)
            im=Image.open(io.BytesIO(raw)).convert('RGB')
            for token in tokens|{key,sha(raw),r.get('source_sha256'),sha(im.tobytes()),sha(ImageOps.mirror(im).tobytes())}:
                if not token:continue
                before,other=seen.setdefault(token,(split,key))
                if before!=split:collisions.append([other,key,token])
            if meta.get('content_rect') and meta.get('camera_sha256')==sha(raw):
                x,y,w,h=meta['content_rect'];im=im.crop((x,y,x+w,y+h))
            sig.append((key,split,perceptual(im),perceptual(ImageOps.mirror(im))))
    for p,states in profiles.items():
        for s in states.values():s['alias_count']=len(s.pop('groups'))
        check(set(states['train']['boxes'])==set(states['valid']['boxes']),p)
    for a,s,h,m in sig:
        if s!='train':continue
        for b,t,k,n in sig:
            if t!='valid':continue
            distance=min((h^k).bit_count(),(h^n).bit_count(),(m^k).bit_count(),(m^n).bit_count())
            if distance<=7:hits.append((a,b,distance))
    counts=Counter(r[1] for r in sig)
    check(counts=={'train':480,'valid':96},counts)
    return dict(dev_sha256=PIN,counts=counts,profiles=profiles,pairs=counts['train']*counts['valid'],collisions=collisions,near=hits)
if __name__=='__main__':print(json.dumps(audit(),indent=2))
