"""Rebuild isolated pet and room development archives. No test export or training."""
import html,io,json,re
from zipfile import ZipFile
from collections import Counter
from statue_herd import sha,audit,pack,Path,Image,norm

root=Path('.codex-tmp/yolo-training')
out=Path('Reports/pet-room-occlusion-20261218')
manifest=Path('TrainingData/pet-room-occlusion-20261218.json')

def main():
    if not __debug__: raise RuntimeError('Assertions required')
    raw=manifest.read_bytes()
    assert sha(raw)=='5cfd7ca63d8fe21f08e3685631b86643093832ceab1e3ee374cfe3a3c3975978'
    doc=json.loads(raw)
    pages={}
    for file,h in doc['metadata'].items():
        data=Path(file).read_bytes()
        assert sha(data)==h
        for p in json.loads(data)['query']['pages']:
            pages[str(p['pageid'])]=p
    base=root/'six-dev-20261218.zip'
    assert sha(base.read_bytes())=='7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa'
    with ZipFile(base) as z:
        items={k:z.read(k) for k in z.namelist() if k.startswith(('pet/','room/'))}
    assert not any('/test/' in k for k in items)
    idx=Path('Reports/six-active-20261218/index.json').read_bytes()
    assert sha(idx)=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740'
    authors=[norm(str(r.get('groups',[]))+str(r.get('source_group',''))) for r in json.loads(idx)['records']]
    extra={}
    for name in ('rider','pack','pose','herd'):
        rows=json.loads(Path('TrainingData/statue-'+name+'-20261218.json').read_bytes())['records']
        for r in rows:
            authors.append(norm(r['author']))
            extra[str(r['id'])]=r,r['boxes']
    labels={manifest.name:raw}
    counts=Counter()
    for r in doc['records']:
        k=r['id']
        page=pages[k]
        i=page['imageinfo'][0]
        m=i['extmetadata']
        assert r['license']==m['LicenseUrl']['value'] and r['license'].replace('http:','https:').startswith(('https://creativecommons.org/licenses/by','https://creativecommons.org/publicdomain/zero/'))
        assert r['source_page']==i['descriptionurl'] and r['title']==page['title']
        assert r['url']==i['thumburl'].split('?')[0]
        assert r['author']==html.unescape(re.sub('<[^>]*>','',m['Artist']['value'])).strip()
        author=norm(r['author'].split(' from ')[0])
        assert author and not any(author in a for a in authors),k
        authors.append(author)
        assert k not in extra
        extra[k]=r,r['boxes']
        data=Path(r['path']).read_bytes()
        assert sha(data)==r['sha256']
        im=Image.open(io.BytesIO(data))
        im.load()
        w,h=im.size
        assert r['size']==[w,h] and im.getexif().get(274,1)==1
        n=r['profile']
        cfg=n+'/data.yaml'
        labels[cfg]=items[cfg]
        names=json.loads(items[cfg].decode().split('names: ')[1])
        lines=[]
        for label,l,t,x,y in r['boxes']:
            assert 0<=l<x<=w and 0<=t<y<=h
            line=f'{names.index(label)} {(l+x)/(2*w):.9f} {(t+y)/(2*h):.9f} {(x-l)/w:.9f} {(y-t)/h:.9f}'
            _,cx,cy,bw,bh=map(float,line.split())
            assert [round((cx-bw/2)*w),round((cy-bh/2)*h),round((cx+bw/2)*w),round((cy+bh/2)*h)]==[l,t,x,y]
            lines.append(line)
            counts[label]+=1
        assert len(lines)==len(set(lines))>=2
        key=n+'/train/labels/occlusion-'+k+'.txt'
        assert key not in items
        items[key]=labels[key]=('\n'.join(lines)+'\n').encode()
        items[n+'/train/images/occlusion-'+k+'.jpg']=data
    result=audit(extra)
    print(result['conflicts'],counts)
    assert not [v for v in result['conflicts'] if any(r['id'] in v[:2] for r in doc['records'])]
    out.mkdir(exist_ok=True,parents=True)
    result.update(manifest=sha(raw),runner=sha(Path(__file__).read_bytes()),counts=counts,
        splits={n:{s:sum(k.startswith(f'{n}/{s}/images/') for k in items) for s in ('train','valid')} for n in ('pet','room')},
        labels=pack(out/'labels.zip',labels),candidate=pack(root/'pet-room-occlusion-dev-20261218.zip',items))
    (out/'audit.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['splits'],result['comparisons'],result['candidate'])
if __name__=='__main__':main()
