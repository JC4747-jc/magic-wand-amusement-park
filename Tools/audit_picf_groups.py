"""Validate grouped review exports and compare pixels without assigning training splits."""
import argparse, io, json, hashlib
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
from PIL import Image, ImageOps, ImageChops, ImageStat
from label_picf import session, read, check, label_contents, sha
from verify_six_644 import inspect_archive

def fingerprint(data,key,group,split):
    with Image.open(io.BytesIO(data)) as im:
        check(im.width*im.height<=16_000_000,'oversize photo')
        rgb=im.convert('RGB')
        h=hashlib.sha256(str(rgb.size).encode())
        h.update(rgb.tobytes())
        # Ignore neutral letterboxing for comparison only. Preserve original pixels and boxes.
        corner=rgb.getpixel((0,0))
        pad=corner[0] if max(corner)-min(corner)<4 else 26
        mask=ImageChops.difference(rgb.convert('L'),Image.new('L',rgb.size,pad)).point(
            lambda v:255 if v>10 else 0)
        rect=mask.getbbox()
        if rect:
            l,t,r,b=rect
            if l>4 and rgb.width-r>4 and abs(l-(rgb.width-r))<=5 and r-l>=rgb.width*.2:
                rgb=rgb.crop((l,0,r,rgb.height))
            elif t>4 and rgb.height-b>4 and abs(t-(rgb.height-b))<=5 and b-t>=rgb.height*.2:
                rgb=rgb.crop((0,t,rgb.width,b))
        thumb=rgb.resize((32,32),Image.Resampling.LANCZOS)
        gray=thumb.convert('L').resize((9,9))
    def bits(pic):
        px=list(pic.tobytes())
        return sum((px[i]>px[i+d])<<j for j,(i,d) in enumerate(
            ( (9*y+x,d) for y in range(8) for x in range(8) for d in (1,9) )))
    return dict(key=key,group=group,split=split,sha=sha(data),pixels=h.digest(),
                thumb=thumb,normal=bits(gray),mirror=bits(ImageOps.mirror(gray)))

def match(a,b):
    if a['sha']==b['sha']:return 'identical_bytes'
    if a['pixels']==b['pixels']:return 'identical_pixels'
    for variant in ('normal','mirror'):
        distance=(a['normal']^b[variant]).bit_count()
        if distance>24:continue
        thumb=b['thumb'] if variant=='normal' else ImageOps.mirror(b['thumb'])
        mae=sum(ImageStat.Stat(ImageChops.difference(a['thumb'],thumb)).mean)/3
        if mae<=16:return 'near_'+variant
    return None

def check_package(folder,group,receipt,archive):
    info=session(folder,group)
    expected=label_contents(info,receipt)
    raw=read(archive,2*1024*1024)
    with ZipFile(io.BytesIO(raw)) as z:
        check(sorted(z.namelist())==sorted(expected),'missing, duplicate or extra label')
        for item in z.infolist():
            data=expected[item.filename]
            check(item.compress_type==ZIP_STORED and item.file_size==item.compress_size==len(data)
                  and z.read(item)==data,'export differs from source receipt')
    return info,sha(raw)

def development_725(root, inputs, links, record=None):
    """Read the two immutable manifests. Ignore old machine-specific YAML paths."""
    reports=Path(__file__).resolve().parents[1]/'Reports'
    def manifest(name,pin):
        data=read(reports/name/'manifest.json',2*1024**2)
        check(sha(data)==pin,name+' changed')
        inputs[name]=pin
        return json.loads(data)
    base=manifest('six-ready-20261219','287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318')
    extra=manifest('indoor-fit-20261219','b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab')
    root=root.resolve(strict=True)
    groups={}
    sides={}
    def item(folder,files,name,key,group,side):
        def verified(rel,cap):
            path=root/folder/rel
            check(path.resolve(strict=True)==path,'redirected path '+rel)
            data=read(path,cap)
            check(sha(data)==files[rel],'changed '+rel)
            return data
        image=verified(name,8*1024**2)
        label=verified(Path(name.replace('/images/','/labels/')).with_suffix('.txt').as_posix(),65536)
        if record:
            record(key,group,side,sha(image),label,base['classes'])
        check(sides.setdefault(group,side)==side,'source group crosses splits')
        if group in groups:
            links[key]=groups[group]
        else:
            groups[group]=key
        return fingerprint(image,key,group,side)
    for t in base['records']:
        yield item('six-candidate-dc27bb2691f4',base['files'],t['path'],t['key'],t['group'],t['side'])
    for t in extra['groups']:
        check(t['side']=='dev-train','unexpected overlay split')
        for profile in t['profiles']:
            name=profile+'/images/'+t['group']+'.jpg'
            yield item('indoor-extra-61b8e9fa31b6',extra['files'],name,profile+'/'+t['group'],t['group'],'train')

def run(packages,dev=None,dev725=None,dev794=None,dev828=None,dev786=None,legacy45=False,dev802=None):
    check(not legacy45 or dev786 is not None,'legacy45 requires dev786')
    check(sum(x is not None for x in (dev,dev725,dev794,dev828,dev786,dev802))<=1,'choose one development set')
    groups=defaultdict(list)
    fingerprints=[]
    inputs={}
    links={}
    counts=Counter()
    extra={}
    if dev802:
        from six802 import screen
        extra['coverage']=screen(dev802,inputs,links,fingerprints,fingerprint)
    if dev786:
        from six786 import screen
        extra['coverage']=screen(dev786,inputs,links,fingerprints,fingerprint)
        if legacy45:
            from legacy45 import extend as add_legacy
            extra['legacy_batches']=add_legacy(inputs,fingerprints,fingerprint)
            extra['coverage']['screened']['legacy']=sum(extra['legacy_batches'].values())
    if dev794 or dev828:
        from picf_inventory import inventory
        extra['coverage']=inventory(dev794 or dev828,inputs,links,fingerprints,development_725,fingerprint)
        if dev828:
            from picf_bug_candidates import extend
            extra['bug_sources']=extend(extra['coverage'],inputs,fingerprints,fingerprint)
    if dev725:
        fingerprints.extend(development_725(dev725,inputs,links))
        check(Counter(f['split'] for f in fingerprints)=={'train':629,'valid':96}
              and len({f['key'] for f in fingerprints})==725,'development coverage')
    if dev:
        cat,_=inspect_archive(dev)
        inputs['dev_sha256']=cat['archive']
        raw=read(Path(__file__).resolve().parents[1]/'Reports/picf-groups-20261218/links.json',16384)
        check(sha(raw)=='c8102e477a463cd2221c662b99430ac841576e2cce206a1ac9e9739bebea9e00','source linkage')
        inputs['links_sha256']=sha(raw)
        for link in json.loads(raw)['links']:
            a='bugs/train/images/'+link['key']+'.jpg'
            b='pet/train/images/'+link['key'].removeprefix('petneg-')+'.jpg'
            x,y=cat['images'][a],cat['images'][b]
            check(x['sha256']==link['training_image_sha256'] and y['sha256']==link['source_sha256']
                  and x['label_sha256']==link['label_sha256']==sha(b''),'unexpected reused image')
            links[a]=b
        with ZipFile(dev) as z:
            for name,item in cat['images'].items():
                data=z.read(name)
                check(sha(data)==item['sha256'],name)
                fingerprints.append(fingerprint(data,name,item['source'],name.split('/')[1]))
    check(len(packages)<=32,'session limit')
    seen=set()
    for folder,group,receipt,archive in packages:
        info,pin=check_package(folder,group,receipt,archive)
        sid=info['id']
        check(sid not in seen,'same capture session submitted twice')
        seen.add(sid)
        groups[group].append(dict(session=sid,source=info['source'],profile=info['scene'],
                                  package_sha256=pin,session_sha256=info['session'],frames=len(info['frames'])))
        for frame in info['frames']:
            data=read(folder/frame['file'],2*1024**2)
            check(sha(data)==frame['sha'],'photo changed during audit')
            fingerprints.append(fingerprint(data,sid+'/'+frame['file'],group,'unassigned'))
    matches=[]
    for i,a in enumerate(fingerprints):
        for j in range(i):
            b=fingerprints[j]
            pair='/'.join(sorted([a['split'],b['split']]))
            counts[pair]+=1
            kind=('shared_source' if dev and (links.get(a['key'])==b['key'] or links.get(b['key'])==a['key'])
                  else match(a,b))
            if kind:
                check(len(matches)<5000,'too many similar frames, review smaller batches')
                matches.append(dict(a=a['key'],b=b['key'],kind=kind,pair=pair,
                                    same_group=a['group']==b['group']))
    return dict(inputs=inputs,groups=groups,images=len(fingerprints),comparisons=counts,keep_together=links,
                review_pairs=matches,training_approved=False,split_assigned=False,
                device_verified=False,test_pixels_used=False,**extra)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',nargs=4,action='append',default=[],metavar=('SESSION_DIR','GROUP','JSON','ZIP'))
    source=p.add_mutually_exclusive_group()
    source.add_argument('--dev',type=Path)
    source.add_argument('--dev725',type=Path,help='parent directory of both development dataset trees')
    source.add_argument('--dev794',type=Path,help='parent of four dataset trees, plus local supplemental cache')
    source.add_argument('--dev828',type=Path,help='as dev794, including 34 unassigned insect frames')
    source.add_argument('--dev786',type=Path,help='786 active development rows plus diagnostic and quarantined images')
    source.add_argument('--dev802',type=Path,help='802 development records plus all 137 quarantined and diagnostic records')
    p.add_argument('--legacy45',action='store_true',help='screen 45 archived holds with --dev786')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    check(args.dev or args.dev725 or args.dev794 or args.dev828 or args.dev786 or args.dev802 or args.capture,'no inputs')
    report=run([(Path(f),g,Path(r),Path(z)) for f,g,r,z in args.capture],args.dev,args.dev725,args.dev794,args.dev828,args.dev786,legacy45=args.legacy45,dev802=args.dev802)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report['images'],report['comparisons'],len(report['review_pairs']))

