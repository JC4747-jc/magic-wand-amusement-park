"""Verify pinned development labels and count coverage without reading blind-test images."""
import io,json,math
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from label_picf import check,read,sha

project=Path(__file__).resolve().parents[1]
reports=project/'Reports'
cache=project/'.codex-tmp/yolo-training'
queues={
    'six-blind-queue-20261218':'ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b',
    'field-groups-20261219':'ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda',
    'sofa-field-20261219':'263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad'}

def inventory(root,inputs,links,frames,base,fingerprint):
    root=root.resolve(strict=True)
    def checked(folder,name,pin):
        path=folder/name
        check(path.resolve(strict=True)==path,'redirected '+name)
        data=read(path,8*1024**2)
        check(sha(data)==pin,'digest '+name)
        return data
    def report(name,pin):
        inputs[name]=pin
        return checked(reports,name,pin)
    blind=set()
    for d,pin in queues.items():
        blind.update(t['hash'] for t in json.loads(report(d+'/queue.json',pin))['mapping'])
    check(len(blind)==110,'blind membership')
    loader=json.loads(report('chair-review-20261219/loader.json','c92213903fd2247511ccb5e85608d9a3b0f75b6e471ae826dc51e5c453a2e7ab'))
    sides={}
    keys=set()
    totals=defaultdict(dict)
    images=defaultdict(set)
    def record(key,group,side,digest,label,names):
        profile,short=key.split('/',1)
        check(digest not in blind and key not in keys,key)
        keys.add(key)
        for token in ('key:'+short,'group:'+group.split('/')[-1],'image:'+digest):
            check(sides.setdefault(token,side)==side,'split conflict '+key)
        images[side].add(digest)
        allowed=names[profile]
        check(set(allowed)==set(loader['profiles'][profile]['train']['classes']),profile)
        hits=Counter()
        for line in label.splitlines():
            n,x,y,w,h=line.split()
            idx=int(n)
            x,y,w,h=map(float,(x,y,w,h))
            check(0<=idx<len(allowed) and w>0 and h>0 and
                  all(math.isfinite(t) and -1e-5<=t<=1.00001 for t in (x-w/2,x+w/2,y-h/2,y+h/2)),key)
            hits[allowed[idx]]+=1
        t=totals[profile].setdefault(side,dict(images=0,empty=0,classes=Counter(),positive_images=Counter()))
        t['images']+=1
        t['empty']+=int(not hits)
        t['classes'].update(hits)
        t['positive_images'].update(hits.keys())
    frames.extend(base(root,inputs,links,record))
    names=json.loads(checked(reports,'six-ready-20261219/manifest.json',inputs['six-ready-20261219']))['classes']
    for layer,folder in [('dining-fit','dining-3520883efcf4'),('chair-review','chair-extra-r1')]:
        doc=json.loads(report(layer+'-20261219/manifest.json',loader['roomManifests'][layer]))
        for name,pin in doc['files'].items():
            if not name.startswith('images/'):continue
            key=Path(name).stem
            rel='labels/'+key+'.txt'
            label=checked(root/folder,rel,doc['files'][rel])
            record('room/'+key,key,'train',pin,label,names)
            frames.append(fingerprint(checked(root/folder,name,pin),'room/'+key,key,'train'))
    for p,part in loader['profiles'].items():
        for side,expected in part.items():
            check(all(totals[p][side][k]==v for k,v in expected.items()),p+'/'+side)
    archive=report('edge-chair-20261219/supplement63.zip','f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152')
    with ZipFile(io.BytesIO(archive)) as z:
        index=json.loads(z.read('index.json'))
        check(not index['independent_test'] and not index['training_approved'] and len(index['held'])==45,'scope')
        for t in index['records']:
            label=z.read(t['member'])
            check(sha(label)==t['label'] and index['classes'][t['profile']]==names[t['profile']],t['key'])
            key=t['profile']+'/'+t['key']
            record(key,t['key'],'supplement',t['image'],label,names)
            frames.append(fingerprint(checked(cache,t['local'],t['image']),key,t['key'],'supplement'))
    check(len(frames)==len(keys)==794 and len(set.union(*images.values()))==790,'coverage')
    return dict(profiles=totals,unique={k:len(v) for k,v in images.items()},held=45,blind_hashes=len(blind))

