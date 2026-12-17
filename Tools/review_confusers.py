"""Append reviewed background candidates without changing any existing labels."""
from six_review import sha,read,base,cache,json,ZipFile,Path
from urllib.request import url2pathname
from urllib.parse import urlsplit

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    prev=base/'six-review-624.html'
    raw=prev.read_bytes()
    assert sha(raw)=='5a23c04f3bb8ace7de4489081e7f629b2e204a2efc17029fa5649f8f2e107f9b'
    head,tail=raw.decode().split('const data=',1)
    data,end=json.JSONDecoder().raw_decode(tail)
    tail=tail[end:]
    assert data['pin']=='a3ce85738bc0c974a49bd82ac5c2883496ff0712756d37eba65cdafe701459d2'
    out=Path('Reports/confusers-20261218')
    audit=read(out/'audit.json','7f27f1d896e7e329c6569a69e468ccacc8544d876253f01638b9ccc56abf40fd')
    assert not audit['conflicts'] and sha((out/'labels.zip').read_bytes())==audit['labels']
    new=[]
    with ZipFile(out/'labels.zip') as z:
        records=z.read('confusers-20261218.json')
        assert sha(records)==audit['manifest']
        for r in json.loads(records)['records']:
            profile=r['profile']
            key='confuser-'+r['id']
            label=z.read(profile+'/train/labels/'+key+'.txt')
            assert label==b'' and r['boxes']==[]
            new.append(dict(key=profile+'/'+key,profile=profile,split='candidate',batch='confusers',
                source=r['author'],image=r['sha256'],label=sha(label),size=r['size'],gt=[],pred=[],fp=0,fn=0))
    delta=(json.dumps(dict(previous=data['pin'],added=new,independent_review=False),ensure_ascii=False,indent=2)+'\n').encode()
    (out/'delta.json').write_bytes(delta)
    data['previous'],data['pin']=data['pin'],sha(delta)
    for r in new:
        r['url']=(base/'confusers-20261218'/(r['key'].split('-')[-1]+'.jpg')).resolve().as_uri()
        data['notes'][r['key']]=dict(check=True,text='负例候选。检查是否有真实盆栽，忽略器皿花纹。' if r['profile']=='plant' else '负例候选。检查是否有可区分树冠和主干的单株，排除电杆与鸟巢。')
    data['rows']=new+data['rows']
    assert len({r['key'] for r in data['rows']})==len({r['image'] for r in data['rows']})==644
    for r in data['rows']:
        u=urlsplit(r['url'])
        assert u.scheme=='file' and not u.netloc
        p=Path(url2pathname(u.path)).resolve()
        assert p.is_relative_to(base.resolve()) or p.is_relative_to(cache.resolve())
        assert sha(p.read_bytes())==r['image']
    tail=tail.replace("'distance',true,true","'distance'").replace("let entries=", """el('mode').add(new Option('瓷器与电杆负例','confusers',true,true));
let entries=""").replace("if(m==='distance')","if(m==='confusers')list=data.rows.filter(r=>(!n||r.profile===n)&&r.batch==='confusers');\n if(m==='distance')").replace("old&&r?.batch==='distance'","old&&r?.batch==='confusers'")
    page=(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()
    (base/'six-review-644.html').write_bytes(page)
    print(sha(page),sha(delta))
if __name__=='__main__':main()
