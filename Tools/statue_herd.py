"""Isolated real-photo diagnostics. Check normalized author handles as well as image hashes."""
from audit_statue_overlap import audit,sha,check
from statue_groups import records
from check_statue_rider import pack
from pathlib import Path
from PIL import Image
import json,re,html,unicodedata

manifest=Path('TrainingData/statue-herd-20261218.json')
out=Path('Reports/statue-herd-20261218')
pin='8c278a1adee788c2d1fc1b3e60445c0243ca656f4b2a9d1d57a8a7224798378e'

def norm(a):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',a).casefold())

def prepare_cases(workspace,names,report):
    assert __debug__ and names==['Statue','BronzeBeast']
    assert sha(manifest.read_bytes())==pin
    doc=json.loads(manifest.read_bytes())
    assert not doc['training_approved']
    folder=workspace/'diagnostic/labels'
    folder.mkdir(parents=True,exist_ok=True)
    files={}
    for r in doc['records']:
        k=str(r['id'])
        file=Path(r['path'])
        assert k not in files and sha(file.read_bytes())==r['sha256']
        im=Image.open(file)
        im.load()
        w,h=im.size
        assert [w,h]==r['size'] and im.getexif().get(274,1)==1
        lines=[]
        for label,l,t,x,y in r['boxes']:
            assert label=='BronzeBeast' and 0<=l<x<=w and 0<=t<y<=h
            line=f'1 {(l+x)/(2*w):.9f} {(t+y)/(2*h):.9f} {(x-l)/w:.9f} {(y-t)/h:.9f}'
            _,a,b,c,d=map(float,line.split())
            assert [round((a-c/2)*w),round((b-d/2)*h),round((a+c/2)*w),round((b+d/2)*h)]==[l,t,x,y]
            lines.append(line)
        (folder/(k+'.txt')).write_bytes(('\n'.join(lines)+'\n').encode())
        files[k]=file
    assert len(files)==7 and sum(len(r['boxes']) for r in doc['records'])==14
    report.update(annotations=pin,adapter=sha(Path(__file__).read_bytes()))
    return files

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    doc=json.loads(manifest.read_bytes())
    root=Path('.codex-tmp/yolo-training/herd-20261218')
    meta=(root/'qs0.json').read_bytes()
    assert sha(meta)==doc['metadata_sha256']
    pages={str(p['pageid']):p for p in json.loads(meta)['query']['pages']}
    prior=json.loads(Path('TrainingData/statue-beast-20261217.json').read_bytes())['held']
    idx=Path('Reports/six-active-20261218/index.json').read_bytes()
    assert sha(idx)=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740'
    active=json.loads(idx)['records']
    extra=records()
    rider=Path('TrainingData/statue-rider-20261218.json').read_bytes()
    assert sha(rider)=='8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0'
    for r in json.loads(rider)['records']:extra[r['id']]=r,r['boxes']
    authors={norm(r['author']) for r,_ in extra.values()}
    for r in doc['records']:
        k=str(r['id'])
        if k in pages:
            p=pages[k];i=p['imageinfo'][0];e=i['extmetadata']
            assert html.unescape(re.sub('<[^>]*>','',e['Artist']['value'])).strip()==r['author']
            assert r['source_page']==i['descriptionurl'] and r['license']==e['LicenseUrl']['value']
            assert r['url']==i['thumburl'].split('?')[0] and r['title']==p['title']
        else:
            source,=[item for item in prior if str(item['id'])==k]
            assert all(r[key]==v for key,v in source.items())
        assert r['license'].startswith('https://creativecommons.org/licenses/by-sa/')
        a=norm(r['author'].split(' from ')[0])
        assert a and a not in authors and k not in extra
        assert not any(a in norm(str(x.get('groups',[]))+str(x.get('source_group',''))) for x in active),k
        authors.add(a)
        extra[k]=r,r['boxes']
    result=audit(extra)
    assert result['conflicts']==[['geo-5453542','geo-7189737','identity or source']]
    files=prepare_cases(root,['Statue','BronzeBeast'],result)
    out.mkdir(parents=True,exist_ok=True)
    labels={'labels/'+k+'.txt':(root/'diagnostic/labels'/(k+'.txt')).read_bytes() for k in files}
    result['labels']=pack(out/'labels.zip',{**labels,manifest.name:manifest.read_bytes(),'classes.txt':b'Statue\nBronzeBeast\n'})
    (out/'audit.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['comparisons'],sha((out/'audit.json').read_bytes()))

if __name__=='__main__':main()
