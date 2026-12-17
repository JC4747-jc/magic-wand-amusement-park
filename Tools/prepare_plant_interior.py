"""Check indoor potted plants and hard negatives and export only labels. No test export or training."""
import html,io,json,re
from zipfile import ZipFile
from collections import Counter
from statue_herd import sha,audit,pack,Path,Image,norm

root=Path('.codex-tmp/yolo-training')
out=Path('Reports/plant-interior-20261218')
manifest=Path('TrainingData/plant-interior-20261218.json')

def main():
    if not __debug__: raise RuntimeError('Assertions required')
    raw=manifest.read_bytes()
    assert sha(raw)=='9e4c618e6b82287af34e63b74bcbaf929d83610d877271a71057dc0a54c0b4bc'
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
        items={k:z.read(k) for k in ('plant/data.yaml','tree/data.yaml','statue/data.yaml')}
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
    previous=Path('TrainingData/pet-room-occlusion-20261218.json').read_bytes()
    assert sha(previous)=='5cfd7ca63d8fe21f08e3685631b86643093832ceab1e3ee374cfe3a3c3975978'
    for r in json.loads(previous)['records']:
        extra[r['id']]=r,r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    held=Path('TrainingData/isolated-groups-20261218.json').read_bytes()
    assert sha(held)=='6419bc4d55833ed6048bf2b38eed24292b282db83f13c89c4b76502af53af668'
    for r in json.loads(held)['records']:
        extra[r['id']]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    trio=Path('TrainingData/trio-20261218.json').read_bytes()
    assert sha(trio)=='3b05851e875f77bf9d6b63d5e2199ea1fcb79b2665328ebbd8a86c1a51399611'
    for r in json.loads(trio)['records']:
        extra[r['id']]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    distance=Path('TrainingData/distance-20261218.json').read_bytes()
    assert sha(distance)=='93b6ce23080f8777d1662fcf11c2e57b180c533215b1a3ecce3efac69e83dd50'
    for r in json.loads(distance)['records']:
        extra[r['id']]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    held=Path('TrainingData/negatives-20261218.json').read_bytes()
    assert sha(held)=='0cc90ffd8e8b3aa6f2680472a25f0c19665dfc94a500a9baef6bc0e26008d21e'
    for r in json.loads(held)['records']:
        extra[r['id']]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    prior=Path('TrainingData/confusers-20261218.json').read_bytes()
    assert sha(prior)=='23fc88d95297e4692c326017d7664c351152c79f50cbbcebf0aa7a47978ea8f3'
    for r in json.loads(prior)['records']:
        assert r['id'] not in extra
        extra[r['id']]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        authors.append(norm(r['author'].split(' from ')[0]))
    assert doc['training_approved'] is doc['independent_review'] is False
    labels={manifest.name:raw}
    counts=Counter()
    for r in doc['records']:
        k=r['id']
        page=pages[k]
        i=page['imageinfo'][0]
        m=i['extmetadata']
        assert r['profile'] in ('plant','tree')
        assert r['license']==m['LicenseUrl']['value'] and r['license'].replace('http:','https:').startswith(('https://creativecommons.org/licenses/by','https://creativecommons.org/publicdomain/zero/'))
        assert r['source_page']==i['descriptionurl'] and r['title']==page['title']
        assert r['url']==i['thumburl'].split('?')[0]
        assert r['author']==html.unescape(re.sub('<[^>]*>','',m['Artist']['value'])).strip()
        author=norm(r['author'].split(' from ')[0])
        assert author and not any(author in a for a in authors),k
        authors.append(author)
        assert k not in extra
        assert r['status']==('DEV_CANDIDATE' if r['boxes'] else 'DEV_NEGATIVE_CANDIDATE')
        # Legacy identity audit expects held inputs. This adapter never supplies class labels to training.
        extra[k]=dict(r,status='HOLD_NOT_NEGATIVE'),r['boxes']
        data=Path(r['path']).read_bytes()
        assert sha(data)==r['sha256']
        im=Image.open(io.BytesIO(data))
        im.load()
        w,h=im.size
        assert r['size']==[w,h] and im.getexif().get(274,1)==1
        n=r['profile']
        cfg=n+'/data.yaml'
        labels[cfg]=items[cfg]
        counts[n]+=1
        key=n+'/train/labels/interior-'+k+'.txt'
        assert key not in labels
        lines=[]
        for tag,x,y,u,v in r['boxes']:
            assert tag=='PottedPlant' and 0<=x<u<=w and 0<=y<v<=h
            line=f'0 {(x+u)/(2*w):.9f} {(y+v)/(2*h):.9f} {(u-x)/w:.9f} {(v-y)/h:.9f}'
            _,a,b,c,d=map(float,line.split())
            assert [round((a-c/2)*w),round((b-d/2)*h),round((a+c/2)*w),round((b+d/2)*h)]==[x,y,u,v]
            assert line not in lines
            lines.append(line)
        labels[key]=''.join(s+'\n' for s in lines).encode()
    assert counts==dict(plant=8) and sum(len(r['boxes']) for r in doc['records'])==10
    result=audit(extra)
    print(result['conflicts'],counts)
    assert not result['conflicts']
    out.mkdir(exist_ok=True,parents=True)
    result.update(training_approved=False,independent_review=False,manifest=sha(raw),runner=sha(Path(__file__).read_bytes()),counts=counts,
        backgrounds=[r['id'] for r in doc['records'] if not r['boxes']],
        labels=pack(out/'labels.zip',labels))
    (out/'audit.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['comparisons'],result['labels'],sha((out/'audit.json').read_bytes()))
if __name__=='__main__':main()





