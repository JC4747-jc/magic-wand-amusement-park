"""Screen new sources without model inference, visual inspection or empty labels."""
from check_open_six_intake import (root,out,template,PAGE,Path,url2pathname,urlsplit,ZipFile,
    guard,source,sha,json,ids,require,aliases,download,difference_hash,fingerprint,Image,io)
from audit_review_sources import audit
import html,re,sys,subprocess,time

folder=root/'six-blind-queue-20261218'
report=Path('Reports')/folder.name
def candidates():
    prior={p.stem.split('-')[-1] for p in root.glob('*/*.jpg') if p.parent!=folder}
    meta=root/'bugs-eval-20261218'
    for p in sorted(meta.glob('meta-*.json')):
        for a in json.loads(p.read_bytes())['query']['pages']:
            k=str(a['pageid'])
            if k in prior or k not in ('1611434','3631163','7194576','88848924'):continue
            info=a['imageinfo'][0]
            m=info['extmetadata']
            author=html.unescape(re.sub('<[^>]*>','',m['Artist']['value'])).strip()
            url=info['url'].split('?')[0]
            require(url.startswith('https://upload.wikimedia.org/wikipedia/commons/'),k)
            yield dict(key='bugs/commons-'+k,page=info['descriptionurl'],author=author,
                       license=m['LicenseUrl']['value'].replace('http:','https:'),url=url,
                       bytes=info['size'],metadata=p.name,metadata_sha256=sha(p.read_bytes()))
    banned=set(ids+['/m/01g317','/m/04bcr3','/m/026qbn5','/m/03m3pdh'])
    wanted={'/m/040b_t','/m/029bxz','/m/0130jx','/m/0fx9l'}
    skip={p.stem for p in (root/'openimages-review/images').glob('*.jpg')}
    pools={}
    for row in source('boxes'):
        k,_,tag=row[:3]
        if tag in banned:skip.add(k)
        if tag in wanted:pools.setdefault(k,set()).add(tag)
    for row in source('images'):
        k,subset,_,page,lic,account,name=row[:7]
        if k in skip or k in prior or len(pools.get(k,()))<2 or subset!='test' or row[-1]!='0.0':continue
        if lic!='https://creativecommons.org/licenses/by/2.0/' or not name.strip():continue
        require(re.fullmatch('[0-9a-f]{16}',k),k)
        yield dict(key='room/'+k,page=page,account=account,author=name,license=lic,
                   tags=sorted(pools[k]),url=f'https://open-images-dataset.s3.amazonaws.com/test/{k}.jpg')

def tokens(x):
    return aliases([x['author'],x['page'],x.get('account','').strip('/').split('/')[-1]])|{'id:'+x['key'].split('/')[1]}

def main(fetch):
    guard()
    reserved=set()
    audit(reserved)
    prior=[]
    for x in template(PAGE)[1]['rows']:
        p=Path(url2pathname(urlsplit(x['url']).path))
        prior.append(fingerprint(p.read_bytes(),x['image']))
    with ZipFile(root/'six-active-20261218.zip') as z:
        idx=z.read('index.json')
        require(sha(idx)=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740','index')
        for x in json.loads(idx)['records']:
            if x['split']=='test':prior.append(fingerprint(z.read(x['image']),x['image_sha256']))
    raw=(out/'intake.json').read_bytes()
    require(sha(raw)=='1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8','previous')
    for x in json.loads(raw)['records']:
        profile='plant' if x['boxes'][0][0]==4 else 'room'
        reserved.update(tokens(dict(x,key=profile+'/'+x['id'])))
        prior.append(fingerprint((out/profile/'images'/(x['id']+'.jpg')).read_bytes(),x['sha256']))
    require(len(prior)==800,'comparison')
    if fetch:folder.mkdir(exist_ok=False)
    records=[]
    quota={'bugs':2,'room':2}
    start=time.monotonic()
    tries=0
    for x in candidates():
        key=x['key']
        profile,k=key.split('/')
        if quota[profile]==0 or tokens(x)&reserved:continue
        path=folder/(k+'.jpg')
        guard()
        if fetch:
            if tries>=10 or time.monotonic()-start>85:break
            tries+=1
            try:data=download(x['url'],2097152)
            except subprocess.SubprocessError as e:
                print(key,type(e).__name__,getattr(e,'returncode',''))
                continue
        elif path.exists():data=path.read_bytes()
        else:continue
        with Image.open(io.BytesIO(data)) as im:
            if im.format!='JPEG' or max(im.size)>4096 or im.getexif().get(274,1)!=1 or len(data)!=x.get('bytes',len(data)):continue
            dh=difference_hash(im)
            n=min((dh^v).bit_count() for v in prior)
            if n<=5 or 'sha:'+sha(data) in reserved:continue
            x.update(sha256=sha(data),size=list(im.size),nearest=n,annotation=None)
        if fetch:path.write_bytes(data)
        prior.append(dh)
        reserved.update(tokens(x))
        records.append(x)
        quota[profile]-=1
        if not any(quota.values()):break
    print([(x['key'],x['nearest']) for x in records],quota)
    require(not any(quota.values()),'incomplete')
    report.mkdir(exist_ok=True)
    doc=dict(records=records,approved=False)
    if fetch:(report/'reserve.json').write_text(json.dumps(doc,indent=2),'utf8')
    else:require(doc==json.loads((report/'reserve.json').read_bytes()),'replay')
if __name__=='__main__':main('--fetch' in sys.argv)
