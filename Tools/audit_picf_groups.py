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

def run(packages,dev=None):
    groups=defaultdict(list)
    fingerprints=[]
    inputs={}
    links={}
    counts=Counter()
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
            kind=('shared_source' if links.get(a['key'])==b['key'] or links.get(b['key'])==a['key']
                  else match(a,b))
            if kind:
                check(len(matches)<5000,'too many similar frames, review smaller batches')
                matches.append(dict(a=a['key'],b=b['key'],kind=kind,pair=pair,
                                    same_group=a['group']==b['group']))
    return dict(inputs=inputs,groups=groups,images=len(fingerprints),comparisons=counts,keep_together=links,
                review_pairs=matches,training_approved=False,split_assigned=False,
                device_verified=False,test_pixels_used=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',nargs=4,action='append',default=[],metavar=('SESSION_DIR','GROUP','JSON','ZIP'))
    p.add_argument('--dev',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    check(args.dev or args.capture,'no inputs')
    report=run([(Path(f),g,Path(r),Path(z)) for f,g,r,z in args.capture],args.dev)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report['images'],report['comparisons'],len(report['review_pairs']))

