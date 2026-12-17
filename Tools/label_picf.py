"""One PICF session -> local annotation page -> unassigned YOLO review ZIP."""
import argparse, json, re, io
from pathlib import Path
from zipfile import ZipFile
from capture_picf_dataset import ROOT, Limits, inspect_jpeg, sha

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(path, cap):
    with path.open('rb') as f:
        raw=f.read(cap+1)
    check(len(raw)<=cap, 'oversize '+path.name)
    return raw

def unique(pairs):
    obj=dict(pairs)
    check(len(obj)==len(pairs),'duplicate keys')
    return obj

def session(folder, group):
    raw=read(folder/'session.json',512*1024)
    s=json.loads(raw,object_pairs_hook=unique)
    sid=s['session_id']
    check(all(re.fullmatch('[a-z0-9][a-z0-9-]{3,60}',v) for v in (sid,group)), 'session/group')
    check(sid==folder.name==s['capture_family'] and s['schema']==1 and s['stop_reason']
          and s['purpose']=='CAPTURE_ONLY_NO_INFERENCE_OR_LABELS', 'unfinished or wrong capture')
    check(s['declared_source'] in ('unknown','editor_synthetic','pico_camera_claimed'), 'source')
    cat=read(ROOT/'Reports/six-644-20261218/catalog.json',1024*1024)
    check(sha(cat)=='dadee74823f58716bf2422c37b2635974177d4610e786892c99c47456e29e398','catalog')
    scene=s['scene']
    profiles=json.loads(cat)['profiles']
    check(scene in profiles,'unsupported scene')
    limits=Limits()
    check(0<len(s['records'])<=limits.images,'image count')
    frames=[]
    seen=set()
    total=0
    for i,r in enumerate(s['records'],1):
        key=f'images/{i:04}.jpg'
        path=(folder/key).resolve()
        check(r['image']==key and path.is_relative_to(folder.resolve()) and r['capture_family']==sid,'frame path/group')
        check(r['wire_scene'] in (None,scene),'wire scene differs from session')
        data=read(path,limits.jpeg_bytes)
        total+=len(data)
        check(total<=limits.stored_bytes and len(data)==r['bytes'] and sha(data)==r['sha256'],'image changed')
        pixel=inspect_jpeg(data,r['width'],r['height'],limits)
        check(pixel==r['pixel_sha256'] and pixel not in seen,'duplicate or changed pixels')
        seen.add(pixel)
        frames.append(dict(url=path.as_uri(),w=r['width'],h=r['height'],sha=r['sha256'],
                           pixel=pixel,wire=r['wire_scene'],file=key))
    check(total==s['stored_image_bytes'],'byte count')
    return dict(id=sid,group=group,scene=scene,source=s['declared_source'],names=profiles[scene],
                session=sha(raw),frames=frames,split=None,training_approved=False,
                device_domain_verified=False,independent_project_test_eligible=False)

def page(info, output):
    template=Path(__file__).with_name('label_picf.html').read_text(encoding='utf8')
    with output.open('x',encoding='utf8') as f:
        f.write(template.replace('/*DATA*/',json.dumps(info).replace('<',r'\u003c')))

def label_contents(info, receipt):
    raw=read(receipt,512*1024)
    doc=json.loads(raw,object_pairs_hook=unique)
    check(doc['session']==info['session'] and doc['group']==info['group'] and doc['names']==info['names'],'stale receipt')
    frames=info['frames']
    check(isinstance(doc['rows'],list) and len(doc['rows'])==len(frames),'incomplete receipt')
    prefix='unverified' if info['source']=='pico_camera_claimed' else 'excluded'
    folder=prefix+'/'+info['scene']+'/'+info['group']+'/'+info['id']+'/'
    labels={}
    records=[]
    for i,(r,a) in enumerate(zip(frames,doc['rows']),1):
        check(a['sha']==r['sha'],'frame mismatch')
        boxes=a['boxes']
        state=a['state']
        check(isinstance(boxes,list) and len(boxes)<=200 and
              ((state=='positive' and boxes) or (state in ('negative','hold') and not boxes)),'unreviewed or invalid state')
        w,h=r['w'],r['h']
        lines=[]
        for b in boxes:
            check(isinstance(b,list) and len(b)==5 and all(type(v) is int for v in b),'integer pixel box')
            c,x,y,X,Y=b
            check(0<=c<len(info['names']) and 0<=x<X<=w and 0<=y<Y<=h,'invalid class/box')
            lines.append(f'{c} {(x+X)/(2*w):.9f} {(y+Y)/(2*h):.9f} {(X-x)/w:.9f} {(Y-y)/h:.9f}\n')
        check(len(set(lines))==len(lines),'duplicate box')
        record={k:v for k,v in r.items() if k!='url'}
        record.update(state=state,boxes=boxes)
        if state!='hold':
            name=folder+f'labels/{i:04}.txt'
            labels[name]=''.join(lines).encode()
            record.update(label=name,label_sha256=sha(labels[name]))
        records.append(record)
    manifest=dict(info,frames=records,receipt=sha(raw))
    labels['manifest.json']=json.dumps(manifest,indent=2).encode()
    return labels

def export(info, receipt, output):
    contents=label_contents(info,receipt)
    buf=io.BytesIO()
    with ZipFile(buf,'w') as z:
        for key,data in contents.items():
            z.writestr(key,data)
    with output.open('xb') as f:
        f.write(buf.getvalue())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('group',help='Same site and subject across takes must share this ID')
    p.add_argument('output',type=Path)
    p.add_argument('--receipt',type=Path)
    args=p.parse_args()
    info=session(args.folder,args.group)
    if args.receipt:
        export(info,args.receipt,args.output)
    else:
        page(info,args.output)
    print(info['id'],info['scene'],info['source'],len(info['frames']),'UNASSIGNED')

