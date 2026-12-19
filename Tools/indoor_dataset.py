"""Bind indoor development additions to the unchanged 716 split. No test image access."""
import html,re,json
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
from indoor_router import inputs, binding
from indoor_hard import pool,root,canonical,save,sha,pinned,require
from materialize_six_candidates import target,verify,template,reserve
from windows_statue_training_policy import digest
from train_six_transfer import prepare_716
from collections import Counter
out=Path('Reports/indoor-fit-20261219')
dest=target.parent/'indoor-extra-61b8e9fa31b6'
source=Path('Reports/indoor-router-20261219')
meta=['meta-0','meta-90','meta-315','meta-0','meta-45','more','meta-45','meta-0']
def materialize():
    reserve()
    base=json.loads(pinned(Path('Reports/six-ready-20261219/manifest.json'),'287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'))
    page=root/'indoor-revised-review.html'
    results=json.loads(pinned(source/'results.json','81bd0738cbe7aaa51efd54d8a733997fbaefce900e148652746e572de7546071'))
    pinned(page,results['page'])
    rows={r['key']:r for r in template(page)[1]['rows']}
    poolmap={r['id']:r for r in pool()[0]}
    files={}
    evidence=[]
    added={}
    classes={}
    with ZipFile(BytesIO(pinned(source/'labels.zip',results['labels']))) as z:
        for record,filename in zip(inputs(),meta,strict=True):
            s=record['source']
            key=record['group']
            require(s==poolmap[s['id']] and s['sha256'] not in base['files'].values() and record['distance']>7,key)
            raw=(root/s['metadata']).parent/(filename+'.json')
            entry,=[e for e in json.loads(raw.read_bytes())['query']['pages'] if e.get('pageid')==s['id']]
            info=entry['imageinfo'][0]
            ext=info['extmetadata']
            author=html.unescape(re.sub('<[^>]+>','',ext['Artist']['value'])).strip()
            require(author==s['author'] and entry['title']==s['title'] and info['descriptionurl']==s['source_page']
                    and info['thumburl'].split('?')[0]==s['url'] and ext['LicenseUrl']['value']==s['license']
                    =='https://creativecommons.org/licenses/by-sa/4.0',key)
            image=pinned(Path(s['path']),s['sha256'])
            with Image.open(BytesIO(image)) as im:
                im.load()
                require(list(im.size)==s['size'] and im.format=='JPEG' and im.getexif().get(274,1)==1,key)
            evidence.append(dict(group=key,metadata=raw.as_posix(),digest=digest(raw),author=author,
                license=s['license'],page=s['source_page'],reported=[info['thumbwidth'],info['thumbheight']],
                decoded=s['size'],profiles=sorted(record['targets']),side='dev-train',image=s['sha256']))
            for p,t in record['targets'].items():
                k=p+'/'+key
                r=rows[k]
                label=z.read(t['member'])
                require(r['image']==s['sha256'] and r['label']==sha(label) and r['size']==s['size'],k)
                verify(label,r)
                files[p+'/images/'+key+'.jpg']=image
                files[t['member']]=label
                added[p]=added.get(p,0)+1
                classes.setdefault(p,Counter()).update(n for n,_ in r['gt'])
    require(added=={'room':7,'plant':2} and len(rows)==9 and len({s['image'] for s in evidence})==8,'coverage')
    stats={}
    for p in added:
        path,names,result=prepare_716(p)
        stats[p]=result['profiles'][p]
        train=stats[p]['train']
        train['images']+=added[p]
        for n,c in classes[p].items():train['classes'][n]+=c
        files[p+'/data.yaml']=canonical(dict(train=[(path.parent/'train/images').as_posix(),(dest/p/'images').as_posix()],
            val=(path.parent/'valid/images').as_posix(),names=names))
    require(dest.resolve()==dest,'unexpected target')
    for f,b in files.items():
        require((dest/f).resolve()==dest/f,f)
        save(dest/f,b)
    doc=dict(source=digest(binding),labels=results['labels'],base=base['pins'],baseManifest=result['dev_sha256'],
        files={f:sha(b) for f,b in files.items()},groups=evidence,profiles=stats,approved=False)
    save(out/'manifest.json',canonical(doc))
    print(digest(out/'manifest.json'),stats)
def prepare_indoor(profile):
    raw=pinned(out/'manifest.json','b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab')
    doc=json.loads(raw)
    path,names,result=prepare_716(profile)
    require(profile in doc['profiles'] and result['dev_sha256']==doc['baseManifest'],'base')
    require(dest.resolve()==dest and {p.relative_to(dest).as_posix():digest(p) for p in dest.rglob('*') if p.is_file()}==doc['files'],'changed additions')
    return dest/profile/'data.yaml',names,dict(dev_sha256=sha(raw),profiles=doc['profiles'])

if __name__=='__main__':materialize()
