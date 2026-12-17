"""Extend the frozen review queue without modifying its records or local storage."""
from six_review import base,cache,out,sha,read,Path,json,ZipFile
from urllib.request import url2pathname
from urllib.parse import urlsplit

def main():
    if not __debug__:raise RuntimeError("Assertions required")
    previous='596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722'
    rows=read(out/'queue.json',previous)['queue']
    notes=read(out/'visual.json','54eaf6c90db3fa2093b53bce948d6ae5e7463c311c9b2a938bf657b3c30351c6')['notes']
    old=json.JSONDecoder().raw_decode((base/'six-review.html').read_text('utf8').split('const data=',1)[1])[0]
    assert old['pin']==previous
    urls={}
    for row in old['rows']:
        url=urlsplit(row.pop('url'))
        assert url.scheme=='file' and not url.netloc
        path=Path(url2pathname(url.path)).resolve()
        assert path.is_relative_to(cache.resolve()) and sha(path.read_bytes())==row['image']
        urls[row['key']]=path.as_uri()
    assert old['rows']==rows
    parent=Path('Reports/pet-room-occlusion-20261218')
    audit=read(parent/'audit.json','24bf6dc3d0c2720f6a18e211c10d0b974f97464814bda7e840882249d5385ef5')
    assert not audit['conflicts'] and not audit['training_approved']
    labels=parent/'labels.zip'
    assert sha(labels.read_bytes())==audit['labels']
    new=[]
    with ZipFile(labels) as z:
        manifest=z.read('pet-room-occlusion-20261218.json')
        assert sha(manifest)==audit['manifest']
        for r in json.loads(manifest)['records']:
            n=r['profile']
            key=n+'/occlusion-'+r['id']
            image=Path(r['path']).resolve()
            assert sha(image.read_bytes())==r['sha256']
            urls[key]=image.as_uri()
            names=json.loads(z.read(n+'/data.yaml').decode().split('names: ')[1])
            label=z.read(n+'/train/labels/occlusion-'+r['id']+'.txt')
            gt=[]
            w,h=r['size']
            for line in label.splitlines():
                c,x,y,a,b=map(float,line.split())
                gt.append([names[int(c)],[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]])
            assert [[c,*b] for c,b in gt]==r['boxes']
            new.append(dict(key=key,profile=n,split='candidate',batch='occlusion',image=r['sha256'],label=sha(label),
                            source=r['author'],size=r['size'],gt=gt,pred=[],fp=0,fn=0))
    rows=new+rows
    assert len(urls)==len(rows)==len({r['image'] for r in rows})==614 and sum(len(r['gt']) for r in rows)==730
    assert all(r['split'] in ('train','candidate','valid') for r in rows)
    report=Path('Reports/review-occlusion-20261218')
    report.mkdir(exist_ok=True)
    delta=(json.dumps(dict(previous=previous,added=new,independent_review=False),ensure_ascii=False,indent=2)+'\n').encode()
    (report/'delta.json').write_bytes(delta)
    visual=json.loads((report/'visual.json').read_bytes())
    assert visual['delta']==sha(delta) and not visual['independent_review']
    notes.update({r['key']:v for r,v in zip(new,visual['notes'],strict=True)})
    payload=dict(pin=sha(delta),previous=previous,rows=[dict(r,url=urls[r['key']]) for r in rows],notes=notes)
    template=Path('Tools/six_review.html').read_text('utf8')
    page=template.replace('/*DATA*/',json.dumps(payload).replace('<',r'\u003c'))
    (base/'six-review-614.html').write_bytes(page.encode())
    print(sha(delta),sha(page.encode()))
if __name__=='__main__':main()
