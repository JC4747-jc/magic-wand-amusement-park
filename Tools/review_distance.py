"""Extend the frozen review queue without modifying its records or local storage."""
from six_review import base,cache,out,sha,read,Path,json,ZipFile
from urllib.request import url2pathname
from urllib.parse import urlsplit

def main():
    if not __debug__:raise RuntimeError("Assertions required")
    previous='0ea4559af62f369185b38510fb5e6086d7161fcb0fc70a99f80002a312f03f12'
    page=(base/'six-review-614.html').read_bytes()
    assert sha(page)=='f353f39886d74ab08bb283a91bacb16154aea982c16f50e3ab69770d6bb29c54'
    old=json.JSONDecoder().raw_decode(page.decode().split('const data=',1)[1])[0]
    assert old['pin']==previous
    rows=old['rows']
    notes=old['notes']
    urls={}
    for r in rows:
        url=urlsplit(r.pop('url'))
        assert url.scheme=='file' and not url.netloc
        path=Path(url2pathname(url.path)).resolve()
        assert path.is_relative_to(base.resolve()) or path.is_relative_to(cache.resolve())
        assert sha(path.read_bytes())==r['image']
        urls[r['key']]=path.as_uri()
    parent=Path('Reports/distance-20261218')
    audit=read(parent/'audit.json','2f04decb6738f54b6210e560a21ef9db254aef19ade664b1e13f916f7d683ec3')
    assert not audit['conflicts'] and not audit['training_approved']
    labels=parent/'labels.zip'
    assert sha(labels.read_bytes())==audit['labels']
    new=[]
    with ZipFile(labels) as z:
        manifest=z.read('distance-20261218.json')
        assert sha(manifest)==audit['manifest']
        for r in json.loads(manifest)['records']:
            n=r['profile']
            key=n+'/distance-'+r['id']
            image=Path(r['path']).resolve()
            assert sha(image.read_bytes())==r['sha256']
            urls[key]=image.as_uri()
            names=json.loads(z.read(n+'/data.yaml').decode().split('names: ')[1])
            label=z.read(n+'/train/labels/distance-'+r['id']+'.txt')
            gt=[]
            w,h=r['size']
            for line in label.splitlines():
                c,x,y,a,b=map(float,line.split())
                gt.append([names[int(c)],[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]])
            assert [[c,*b] for c,b in gt]==r['boxes']
            new.append(dict(key=key,profile=n,split='candidate',batch='distance',image=r['sha256'],label=sha(label),
                            source=r['author'],size=r['size'],gt=gt,pred=[],fp=0,fn=0))
    rows=new+rows
    assert len(urls)==len(rows)==len({r['image'] for r in rows})==624 and sum(len(r['gt']) for r in rows)==758
    assert all(r['split'] in ('train','candidate','valid') for r in rows)
    report=Path('Reports/distance-20261218')
    report.mkdir(exist_ok=True)
    delta=(json.dumps(dict(previous=previous,added=new,independent_review=False),ensure_ascii=False,indent=2)+'\n').encode()
    (report/'delta.json').write_bytes(delta)
    for r in new:
        notes[r['key']]=dict(check=True,text='核对树冠、根部和远景枝条。' if r['profile']=='tree' else '核对花盆个数、垂枝及边缘截断。')
    payload=dict(pin=sha(delta),previous=previous,rows=[dict(r,url=urls[r['key']]) for r in rows],notes=notes)
    template=Path('Tools/six_review.html').read_bytes()
    assert sha(template)=='bca1c21964d1b6f274dc8bbdd0573027bce60539929dda2c1ec82b0885dec8fe'
    template=template.decode().replace("'occlusion',true,true","'occlusion'").replace('let entries=',"""el('mode').add(new Option('远景盆栽与树','distance',true,true));
let entries=""").replace("if(m==='occlusion')","if(m==='distance')list=data.rows.filter(r=>(!n||r.profile===n)&&r.batch==='distance');\n if(m==='occlusion')").replace("old&&r?.batch==='occlusion'","old&&r?.batch==='distance'")
    page=template.replace('/*DATA*/',json.dumps(payload).replace('<',r'\u003c'))
    (base/'six-review-624.html').write_bytes(page.encode())
    print(sha(delta),sha(page.encode()))
if __name__=='__main__':main()

