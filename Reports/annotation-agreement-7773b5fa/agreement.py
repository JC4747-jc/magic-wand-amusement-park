"""Private adjudicator tool. Never distribute its output to blind reviewers."""
import sys,json,argparse
from pathlib import Path
from zipfile import ZipFile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'Tools'))
from check_review_inbox import metadata,validate,read,sha,require
from collect_six_reserve import root,out

def pinned(path,digest):
    raw=read(path,2000000)
    require(sha(raw)==digest,str(path))
    return json.loads(raw)

def decode(raw,digest,names,size):
    require(sha(raw)==digest,'label hash')
    w,h=size
    boxes=[]
    for line in raw.decode().splitlines():
        if not line.strip():continue
        i,*parts=line.split()
        x,y,a,b=map(float,parts)
        require(0<=int(i)<len(names) and 0<a<=1 and 0<b<=1 and 0<=x<=1 and 0<=y<=1,'label')
        boxes.append([names[int(i)],w*(x-a/2),h*(y-b/2),w*(x+a/2),h*(y+b/2)])
    return boxes

def references(filename,q,names):
    R=D.parent
    refs={}
    by={r['hash']:r for r in q['mapping']}
    def add(h,raw,digest):
        item=by[h]
        require(h not in refs,'duplicate source')
        refs[h]=decode(raw,digest,names[item['key'].split('/')[0]],item['size'])
    if filename=='blind-review.json':
        lock=pinned(R/'six-test-lock-20261218/test.json','69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
        with ZipFile(root/'six-active-20261218.zip') as z:
            for r in lock['records']:
                h=r['image_sha256']
                if h in by:add(h,z.read(r['label']),r['label_sha256'])
        new=pinned(out/'intake.json','1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8')
        for r in new['records']:
            h=r['sha256']
            profile=by[h]['key'].split('/')[0]
            add(h,read(out/profile/'labels'/(r['id']+'.txt'),100000),r['label_sha256'])
        extra=pinned(R/'six-blind-queue-20261218/reserve.json','c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11')
        for r in extra['records']:
            require(r['sha256'] not in refs,'reserve collision')
            refs[r['sha256']]=None
    elif filename=='field-blind-review.json':
        folder=R/'field-groups-20261219'
        doc=pinned(folder/'audit.json','28b78b28ca3e2e3ac12cf4a07b5a452fc6e79bb972f488bf110c2d71ea115640')
        with ZipFile(folder/'pending-labels.zip') as z:
            for k,r in doc['groups'].items():
                profile,group=k.split('/')
                add(r['image'],z.read(profile+'/labels/'+group+'.txt'),r['label'])
    else:
        doc=pinned(R/'sofa-field-20261219/binding.json','9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b')
        for r in doc['records']:
            if 'hold' not in r:refs[r['sha256']]=[[label,*box] for label,box in r['gt']]
    require(refs.keys()==by.keys(),'reference set')
    return refs

def iou(a,b):
    _,x,y,X,Y=a
    _,u,v,U,V=b
    overlap=max(0,min(X,U)-max(x,u))*max(0,min(Y,V)-max(y,v))
    return overlap/((X-x)*(Y-y)+(U-u)*(V-v)-overlap)

def compare(ref,answer):
    if answer['status']=='hold':return 'hold'
    if ref is None:return 'no_reference'
    boxes=answer['boxes']
    if len(ref)!=len(boxes):return 'count'
    if sorted(a[0] for a in ref)!=sorted(b[0] for b in boxes):return 'class'
    # Augmenting paths prevent an arbitrary box order from hiding a full match.
    owner={}
    def match(i,visited):
        for j,b in enumerate(boxes):
            if j in visited or ref[i][0]!=b[0] or iou(ref[i],b)<.5:continue
            visited.add(j)
            if j not in owner or match(owner[j],visited):
                owner[j]=i
                return True
        return False
    return 'consistent' if all(match(i,set()) for i in range(len(ref))) else 'location'

def process(folder):
    names,queues=metadata()
    report={}
    for filename,q in queues.items():
        file=folder/filename
        if not file.exists():
            report[filename]={'state':'missing'}
            continue
        raw=read(file,2000000)
        validate(raw,q,names)
        answers=json.loads(raw.decode('utf-8-sig'))['answers']
        refs=references(filename,q,names)
        rows={h:compare(refs[h],a) for h,a in answers.items()}
        report[filename]=dict(state='compared',sha256=sha(raw),version=q['version'],rows=rows)
    return dict(approved=False,independence_verified=False,batches=report)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    folder=parser.parse_args().folder
    require(folder.is_dir(),'missing directory')
    result=process(folder)
    print(json.dumps(result,indent=2))
    sys.exit(int(any(v['state']=='missing' for v in result['batches'].values())))
