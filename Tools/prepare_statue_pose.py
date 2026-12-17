"""Create an isolated rider pose development archive from the previous multi-animal candidate."""
import json,html,re,io
from zipfile import ZipFile
from PIL import Image
from statue_herd import norm,sha,Path,records,audit,pack

root=Path('.codex-tmp/yolo-training')
out=Path('Reports/statue-pose-20261218')
manifest=Path('TrainingData/statue-pose-20261218.json')

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    raw=manifest.read_bytes()
    assert sha(raw)=='076768c9f127c49aa2cfbb973ac395bdbbc27c69d6468bfb15c8c5c465b2987c'
    doc=json.loads(raw)
    assert not doc['training_approved']
    pages={}
    for p,h in doc['metadata'].items():
        b=(root/'pose-20261218'/p).read_bytes()
        assert sha(b)==h
        pages.update({str(v['pageid']):v for v in json.loads(b)['query']['pages']})
    active=Path('Reports/six-active-20261218/index.json').read_bytes()
    assert sha(active)=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740'
    extra=records()
    for name,pin in [('pack','a3088003abf0a2565cd0ed48a1bdd7f17b50c4fc5e674f7b5684942ffaee459f'),('rider','8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0'),
                     ('herd','8c278a1adee788c2d1fc1b3e60445c0243ca656f4b2a9d1d57a8a7224798378e')]:
        old=Path('TrainingData/statue-'+name+'-20261218.json').read_bytes()
        assert sha(old)==pin
        for r in json.loads(old)['records']:extra[str(r['id'])]=r,r['boxes']
    authors=[norm(str(x.get('groups',[]))+str(x.get('source_group',''))) for x in json.loads(active)['records']]
    authors.extend(norm(r['author']) for r,_ in extra.values())
    base=root/'statue-pack-dev-20261218.zip'
    assert sha(base.read_bytes())=='5e16a7c7332c1bf67ebc0bcbf95e633b970e14c7ce8cecca7a2cc482afc05da4'
    with ZipFile(base) as z:items={k:z.read(k) for k in z.namelist()}
    labels={}
    for r in doc['records']:
        k=r['id']
        p=pages[k];i=p['imageinfo'][0];e=i['extmetadata']
        assert r['title']==p['title'] and r['source_page']==i['descriptionurl']
        assert r['url']==i['thumburl'].split('?')[0] and r['license']==e['LicenseUrl']['value']
        assert r['license'].replace('http://','https://').startswith(('https://creativecommons.org/licenses/by','https://creativecommons.org/publicdomain/zero/'))
        assert r['author']==html.unescape(re.sub('<[^>]*>','',e['Artist']['value'])).strip()
        a=norm(r['author'].split(' at ')[0].split(',')[0])
        assert a and not any(a in v for v in authors) and k not in extra
        authors.append(a)
        image=Path(r['path']).read_bytes()
        im=Image.open(io.BytesIO(image));im.load()
        w,h=im.size
        assert sha(image)==r['sha256'] and [w,h]==r['size'] and im.getexif().get(274,1)==1
        extra[k]=r,r['boxes']
        lines=[]
        for label,l,t,x,y in r['boxes']:
            assert label==['Statue','BronzeBeast'][len(lines)] and 0<=l<x<=w and 0<=t<y<=h
            line=f'{len(lines)} {(l+x)/(2*w):.9f} {(t+y)/(2*h):.9f} {(x-l)/w:.9f} {(y-t)/h:.9f}'
            _,cx,cy,bw,bh=map(float,line.split())
            assert [round((cx-bw/2)*w),round((cy-bh/2)*h),round((cx+bw/2)*w),round((cy+bh/2)*h)]==[l,t,x,y]
            lines.append(line)
        assert len(lines)==2
        items['statue/train/images/pose-'+k+'.jpg']=image
        path='statue/train/labels/pose-'+k+'.txt'
        labels[path]=items[path]=('\n'.join(lines)+'\n').encode()
    assert len(labels)==11 and len(items)==253 and sum(len(b.splitlines()) for b in labels.values())==22
    result=audit(extra)
    assert result['conflicts']==[['geo-5453542','geo-7189737','identity or source']]
    out.mkdir(exist_ok=True,parents=True)
    result['labels']=pack(out/'labels.zip',{**labels,manifest.name:raw,'statue/data.yaml':items['statue/data.yaml']})
    result['candidate']=pack(root/'statue-pose-dev-20261218.zip',items)
    result.update(train=106,valid=20,manifest=sha(raw),runner=sha(Path(__file__).read_bytes()))
    (out/'audit.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['comparisons'],result['candidate'],sha((out/'audit.json').read_bytes()))

if __name__=='__main__':main()

