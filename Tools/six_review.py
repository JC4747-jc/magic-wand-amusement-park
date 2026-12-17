"""Build a local annotation review queue without accessing test pixels."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,io
from collections import Counter
from PIL import Image
from score_six_boxes import score

out=Path('Reports/six-review-20261218')
base=Path('.codex-tmp/yolo-training')
cache=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets')
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={
'six-active-20261218/index.json':'de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740',
'transfer-six-20261218/evidence.json':'5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4',
'six-win-overlap-20261218-3/evidence.json':'cce64689c6d72ede2ef9501e00d44a059327f63dcb7f0d25b411c262843aa96f',
'statue-pose-20261218/comparison.json':'90612fa2c73680e4054e09cf6e48734266c5c06e24d949c47183b2000eda2a4b'}
def read(path,pin):
    b=path.read_bytes()
    assert sha(b)==pin,path
    return json.loads(b)

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    idx,transfer,overlap,pose=[read(Path('Reports')/k,v) for k,v in pins.items()]
    rows=[r for r in idx['records'] if r['split'] in ('train','valid')]
    assert len(rows)==576
    manifests={'rider':'8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0',
        'pack':'a3088003abf0a2565cd0ed48a1bdd7f17b50c4fc5e674f7b5684942ffaee459f',
        'pose':'076768c9f127c49aa2cfbb973ac395bdbbc27c69d6468bfb15c8c5c465b2987c'}
    for name,pin in manifests.items():
        for m in read(Path('TrainingData/statue-'+name+'-20261218.json'),pin)['records']:
            k=name+'-'+m['id']
            rows.append(dict(profile='statue',id=k,image='statue/train/images/'+k+'.jpg',
                label='statue/train/labels/'+k+'.txt',image_sha256=m['sha256'],classes=[v[0] for v in m['boxes']],
                split='candidate',source_group=m['author'],boxes=m['boxes']))
    sources={'six-dev':'7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa',
             'statue-pose-dev':'2e5b59364d198ac5ef99ac08fb4120ac4e767c6882f8437b15f1a2413d6aa0f5'}
    files={}
    for name,h in sources.items():
        f=base/(name+'-20261218.zip')
        assert sha(f.read_bytes())==h
        files[name]=ZipFile(f)
    report=dict(inputs=pins,sources=sources,manifests=manifests,independent_review=False,profiles={},queue=[])
    locations={}
    for r in rows:
        n=r['profile'];k=r['id'];split=r['split'];key=n+'/'+k
        if 'source_group' not in r:r['source_group']=' | '.join(r['groups'])
        assert key not in locations and r['source_group']
        candidate=split=='candidate'
        z=files['statue-pose-dev' if candidate else 'six-dev']
        names=json.loads(z.read(n+'/data.yaml').decode().split('names: ')[1])
        image=z.read(r['image']);label=z.read(r['label'])
        assert sha(image)==r['image_sha256'] and (candidate or sha(label)==r['label_sha256'])
        path=(cache/'statue-pose-2e5b59364d19'/Path(r['image']).relative_to('statue') if candidate else cache/'six-dev-7aaffa9e2d80'/r['image'])
        assert sha(path.read_bytes())==sha(image),path
        locations[key]=path.as_uri()
        im=Image.open(io.BytesIO(image));w,h=im.size
        gt=[]
        for line in label.splitlines():
            c,x,y,bw,bh=map(float,line.split())
            assert c.is_integer() and 0<=c<len(names) and bw>0 and bh>0
            rect=[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]
            assert all(-.01<=v<=lim+.01 for v,lim in zip(rect,[w,h,w,h]))
            gt.append([names[int(c)],rect])
        assert Counter(r['classes'])==Counter(v[0] for v in gt),key
        if candidate:assert [[c,*map(round,b)] for c,b in gt]==r['boxes']
        item=dict(key=key,profile=n,split=split,source=r['source_group'],size=[w,h],image=sha(image),
                  label=sha(label),gt=gt,pred=[],fp=0,fn=0)
        stats=report['profiles'].setdefault(n,dict(images=Counter(),boxes=Counter(),classes={},flagged=0))
        stats['images'][split]+=1;stats['boxes'][split]+=len(gt)
        if split=='valid':
            mode='baseline' if n in ('room','pet','plant') else 'candidate'
            fit=transfer['comparisons'][n]['profiles'][n][mode]
            row=fit['frames'][k]
            assert item['image']==row['image']
            if n=='statue':
                v=pose['trials']['640-0.399']['frames'][k]
                assert v['image']==item['image'] and v['split']=='valid'
                pred,counts,weight=v['selected'],v['pose'],pose['fit']['best']
            elif n=='bugs':
                v=overlap['valid'][n]
                pred,counts,weight=v['frames'][k]['predictions'],v['frames'][k]['counts'],v['weight']
                assert weight==fit['sha256']
            else:pred,counts,weight=row['detections'],row['counts'],fit['sha256']
            assert score(names,gt,pred)==counts,key
            assert stats.setdefault('weight',weight)==weight
            item['pred']=pred
            for c,t in counts.items():
                stats['classes'].setdefault(c,Counter()).update(t)
                for m in ['fp','fn']:item[m]+=t[m]
            stats['flagged']+=int(item['fp']+item['fn']>0)
        report['queue'].append(item)
    assert len(locations)==603 and len({r['image'] for r in report['queue']})==603
    report['queue'].sort(key=lambda r:(-(r['fp']+r['fn']),r['split']!='valid',r['key']))
    out.mkdir(exist_ok=True,parents=True)
    raw=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode()
    (out/'queue.json').write_bytes(raw)
    print([(k,v['images'],v['boxes'],v['flagged']) for k,v in report['profiles'].items()])
    template=Path('Tools/six_review.html')
    if template.exists():
        payload=dict(pin=sha(raw),rows=[dict(r,url=locations[r['key']]) for r in report['queue']])
        visual=json.loads((out/'visual.json').read_bytes())
        assert visual['queue']==payload['pin'] and not visual['independent_review']
        assert set(visual['notes'])=={r['key'] for r in report['queue'] if r['fp'] or r['fn']}
        payload['notes']=visual['notes']
        (base/'six-review.html').write_bytes(template.read_text('utf8').replace('/*DATA*/',json.dumps(payload).replace('<',r'\u003c')).encode())

if __name__=='__main__':main()
