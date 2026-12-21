"""Check and stage only the 16 extra training pairs. Run from repository root."""
import io,sys,json,hashlib
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from collections import Counter
sys.path.insert(0,'Tools')
from audit_picf_groups import fingerprint,match
from six_history import conflicts
from train_six_transfer import prepare_716
from windows_statue_training_policy import ROOT
out=Path(__file__).resolve().parent
reports=out.parent
assert __debug__ and ROOT==Path.cwd() and ROOT==reports.parent
def sha(data):return hashlib.sha256(data).hexdigest()
def checked(p,h):
    raw=p.read_bytes()
    assert sha(raw)==h,p
    return raw
pins={}
def read(name,h):
    pins[name]=h
    return json.loads(checked(reports/name,h))
def write(p,data):
    assert not p.is_symlink()
    if not p.exists():
        with p.open('xb') as f:f.write(data)
    checked(p,sha(data))

base,names,info=prepare_716('tree')
dataset=base.parents[1]
original=read('six-ready-20261219/manifest.json',info['dev_sha256'])
credits=read('six-history-20261219/credits.json',original['pins']['credits'])
protected=[]
for name,h in [
 ('six-blind-queue-20261218','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'),
 ('field-groups-20261219','ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda'),
 ('sofa-field-20261219','263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad')]:
    protected.extend(read(name+'/queue.json',h)['mapping'])
assert len({r['hash'] for r in protected})==110
files=original['files']
samples=[]
def record(k,g,h,raw,label):
    image=Image.open(io.BytesIO(raw))
    boxes=[]
    for line in label.decode().splitlines():
        c,x,y,w,t=map(float,line.split())
        assert c==0 and w>0 and t>0 and 0<=x-w/2 and x+w/2<=1.000001 and 0<=y-t/2 and y+t/2<=1.000001,k
        boxes.append([(x-w/2)*image.width,(y-t/2)*image.height,(x+w/2)*image.width,(y+t/2)*image.height])
    samples.append(dict(index=len(samples),key=k,group=g,image=h,label=sha(label),size=image.size,boxes=boxes))
    return boxes

for row in original['records']:
    k=row['path']
    if not k.startswith('tree/train/'):continue
    label=k.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
    assert len(record(row['key'],row['group'],files[k],checked(dataset/k,files[k]),checked(dataset/label,files[label])))==row['boxes']
assert len(samples)==51
extra={}
seen=[]
for folder,h in [('tree-detail-20261219/r2','fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc'),
                 ('tree-meadow-20261219','971a11394c06df54c568432857ed93052e13fe1efefa7e0c098a1f7d1bc93200')]:
    data=read(folder+'/binding.json',h)
    if 'labels' in data:
        archive=reports/folder/'labels.zip'
        checked(archive,data['labels'])
    for r in data['records']:
        if not r.get('gt'):continue
        src=r['source']
        num=str(src['id'])
        key='tree/commons-'+num
        assert r['status']=='pending-review' and not data['training_approved']
        assert all(key!=q['key'] and num not in q['key'] and r['sha256']!=q['hash'] for q in protected)
        assert not any(num in c['key'] or r['sha256'] in (c['image'],c['original']) for c in credits)
        img=checked(ROOT/'.codex-tmp/yolo-training'/folder.split('/')[0]/(num+'.jpg'),r['sha256'])
        if 'member' in r:
            with ZipFile(archive) as z:lab=z.read(r['member'])
        else:lab=checked(reports/folder/'labels'/(key+'.txt'),r['label'])
        assert sha(lab)==r['label']
        boxes=record(key,key,r['sha256'],img,lab)
        assert len(boxes)==1 and r['gt'][0][0]=='Tree' and list(samples[-1]['size'])==r['size']
        assert max(abs(a-b) for a,b in zip(boxes[0],r['gt'][0][1],strict=True))<.01
        samples[-1].update(binding=folder,source={k:src[k] for k in ('page','title','author','license')})
        credits.append(dict(key=key,side='train',original=r['sha256'],image=r['sha256'],**samples[-1]['source']))
        fp=fingerprint(img,key,key,'train')
        assert not any(match(fp,v) for v in seen)
        seen.append(fp)
        extra['images/'+num+'.jpg']=img
        extra['labels/'+num+'.txt']=lab
assert len(seen)==16 and len(extra)==32 and not conflicts(credits)
def compare(raw,key):
    fp=fingerprint(raw,key,key,'development')
    assert not any(match(v,fp) for v in seen),key
for r in original['records']:
    k=r['path']
    compare(checked(dataset/k,files[k]),k)
miti=read('tree-replay-20261221/plan.json','7791e0a80c8632fa37b8e09036606066717d3a8afde1f78cd5724dd7085e2114')['diagnostic_images'][88:106]
for r in miti:compare(checked(Path(r['source_path']),r['sha256']),r['image_id'])
assert len(original['records'])==716 and len(miti)==18
def stats(rows):
    ratios=[(x1-x0)*(y1-y0)/(r['size'][0]*r['size'][1]) for r in rows for x0,y0,x1,y1 in r['boxes']]
    return dict(images=len(rows),empty=sum(not r['boxes'] for r in rows),boxes=len(ratios),below1pct=sum(v<.01 for v in ratios),below10pct=sum(v<.1 for v in ratios))
manifest=dict(source='b75d3ff9171b15713e07fd4beec03e74bfaeaa59',pins=pins,approved=False,
             checks=dict(protectedMetadata=110,developmentPairs=716*16,diagnosticPairs=18*16,withinPairs=120),
             train=samples,base=stats(samples[:51]),added=stats(samples[51:]),combined=stats(samples),valid=info['profiles']['tree']['valid'])
payload=json.dumps(manifest,ensure_ascii=False,indent=2).encode()
target=dataset.parent/('tree-coverage-'+sha(payload)[:12])
assert target.resolve()==target
for folder in ['images','labels']:(target/'train'/folder).mkdir(parents=True,exist_ok=True)
for name,raw in extra.items():write(target/'train'/name,raw)
yaml=('train: '+json.dumps([(p/'train/images').as_posix() for p in (base.parent,target)])+'\nval: '+(base.parent/'valid/images').as_posix()+'\nnames: ["Tree"]\n').encode()
write(target/'data.yaml',yaml)
assert {p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()}=={'train/'+k for k in extra}|{'data.yaml'}
write(out/'manifest.json',payload)
print(sha(payload),target,sha(yaml))
print(manifest['base'],manifest['added'],manifest['combined'])
