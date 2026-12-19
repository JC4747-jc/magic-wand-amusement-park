"""Bind current development files to historical credits. No blind media access."""
from six_inventory import (guard,Path,sha,pinned,save,canonical,json,require,template,
    PAGE,OUT,Counter,defaultdict,url2pathname,urlsplit,ZipFile,verify)
from urllib.parse import unquote
import re,unicodedata
from PIL import Image
from io import BytesIO
dest=Path('Reports/six-history-20261219')
base=Path('Reports/six-sources-20261219')
inputs={}
def read(path,pin=None):
    path=Path(path)
    b=path.read_bytes()
    h=sha(b)
    require(not pin or h==pin,path)
    inputs[path.as_posix()]=h
    return json.loads(b)

def get(r,*keys):return next((r[k] for k in keys if r.get(k)),None)

def collect(hist):
    sources={}
    def add(h,p,r,original=None,method='image',**kw):
        if h not in hist:return
        require(h not in sources,h)
        c=get(r,'provenance','photo_credit','credit','source') or r
        if not isinstance(c,dict):c=r
        page=get(c,'source_page','OriginalLandingURL','LandingPage','page','object_url','photo_page')
        author=get(c,'author','Author','author_name','photographer')
        institution=get(c,'provider','Institution')
        if 'object_url' in c and 'metmuseum.org' in c['object_url']:institution='The Metropolitan Museum of Art'
        lic=get(c,'LicenseURL','license_url','licenseUrl','license','License','licence','licenseRecorded','rights')
        photo=re.search(r'/photos/(\d+)/',get(c,'image_url','download_url','url') or '')
        photoPage='https://www.inaturalist.org/photos/'+photo[1] if photo and 'inaturalist.org/' in (page or '') else None
        sources[h]=dict(file=str(p),author=author,institution=institution,license=lic,page=page,photoPage=photoPage,
            title=get(c,'title','Title','file_title'),credit=get(c,'media_attribution','AttributionHtml'),
            method=method,original=original or h,**kw)
    lineage=read('Reports/bugs-lineage-20261218/lineage.json','1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec')
    bugs={p:read(p,h) for p,h in lineage['inputs'].items() if p.startswith('TrainingData/')}
    for t in lineage['records']:
        p='TrainingData/bugs-'+t['manifest']+'.json'
        r=get(bugs[p],'records','rows')[t['index']]
        h=t['image']
        require(hist[h]['key']=='bugs/'+t['key'] and t['split']==hist[h]['side'],t['key'])
        require(t['source'] in r.values() and t['original'] in r.values(),t['key'])
        add(h,p,r,t['original'],t['method'],row=t['index'],frame=r.get('frame_index'))
    pins=read('Reports/six-r2-groups-20261218/check.json','1a56d23e25893ae60306dc62742da7fbee2dbc5b74f87a929172bbdf64200366')['pins']
    for p,h in pins.items():
        if p.startswith('TrainingData/') and not p.startswith('TrainingData/bugs-'):
            for i,r in enumerate(read(p,h)['records']):
                crop=r.get('crop')
                add(r.get('sha256'),p,r,r['source']['sha256'] if crop else None,
                    'crop' if crop else 'image',row=i,crop=crop)
    for p in ['TrainingData/tree-profile-split-v1.json','TrainingData/statue-profile-split-v4.json',
              'TrainingData/room-furniture-coco-development-split-20261122.json',
              'Reports/pet-v2-background-20261121/frozen-v2.json']:
        for i,r in enumerate(read(p)['records']):
            h=r['sha256']
            if h not in hist:continue
            require(hist[h]['key'].split('/')[1]==r['image_id'] and hist[h]['side']==r['split'],r['image_id'])
            parent=r.get('source_parent')
            add(h,p,r,method='crop-parent-id-only' if 'crop' in r['image_id'] else 'image',row=i,parent=parent)
    path='.codex-tmp/yolo-training/openimages-review/potted-p40.json'
    official={r['image_id']:r['official_metadata'] for r in read(path,'10f18af70fd3e9e6eadbfbf8fd939d974889177331914f9f6f516be3de20fc89')['records']}
    for v,k in enumerate(['3f26f78e96430d20','133667cd04b760e7'],1):
        p=f'TrainingData/pottedplant-local-review-v{v}.json'
        r,=[r for r in read(p)['records'] if r['image_id']==k]
        require(official[k]['ImageID']==k and hist[r['image_sha256']]['key']=='plant/'+k,k)
        add(r['image_sha256'],p,official[k],official=path)
    require(set(sources)==set(hist),'coverage')
    return sources

def audit():
    guard()
    proposal=read(base/'proposal.json','b0a49637f7bc9f41ae29cf7c77c6271f83b31589149841597348b601345aedca')
    fresh={r['key']:r for r in read(base/'sources.json','9995a951154083d1e052c279932559254baf5e40a4a868370a3be65b54eaee6c')}
    current=[t for t in proposal['records'] if t['side']!='excluded']
    hist={t['image']:t for t in current if t['reason'] in ('existing','historical train')}
    require(len(hist)==648 and len(current)==730,'proposal')
    sources=collect(hist)
    return current,sources,fresh

def crops(k,s,data):
    spec={
        'tree/7d32c46cba25551b-scope-crop':('openimages-review/images/7d32c46cba25551b.jpg',
            '2eeeba800c582ff3ecef355e740646b6f6d5661d0b9c91e43d9aac6fbe043cce',(260,20,760,550)),
        'tree/commons-6636478-crop-x250-y250-790-840':('tree-coastal-desert-20261120/images/commons-6636478.jpg',
            'c316fb19b43a92608e4f4dfe597d82b9af88abc864bd017bb98d2ca52af0a656',(250,250,790,840)),
        'plant/wiki-109899304':('plant-coco-20261217/wiki-109899304.jpg',
            'db0de7ad31a31c58e3323db1d3bab93c4082ea4e94eebdb66080435c75fa2685',(0,200,960,1280))}
    name,h,box=spec[k]
    parent=pinned(Path('.codex-tmp/yolo-training')/name,h)
    a=Image.open(BytesIO(parent)).convert('RGB').crop(box)
    if k.startswith('tree/'):
        b=Image.open(BytesIO(data)).convert('RGB')
        require(a.size==b.size and a.tobytes()==b.tobytes(),k)
        s['method']='crop-rgb'
    else:
        b=BytesIO()
        a.save(b,'JPEG',quality=97,subsampling=0)
        require(s['original']==h and list(box)==s['crop'] and data==b.getvalue(),k)
        s['method']='crop-jpeg97'
    s.update(original=h,crop=box)

def conflicts(records):
    groups=defaultdict(lambda:defaultdict(list))
    credits={}
    for t in records:
        require(t['side'] in ('train','valid') and t['license'] and (t['author'] or t.get('institution')),t['key'])
        u=urlsplit(t['page'])
        require(u.scheme in ('https','http') and u.hostname,t['key'])
        page=unquote(u.path).rstrip('/').casefold()
        tags={'page:'+u.hostname+page,'original:'+t['original'],'image:'+t['image']}
        if t.get('photoPage'):tags.add('photo:'+t['photoPage'])
        credit=(t['page'],t['author'],t['license'].rstrip('/'))
        require(credits.setdefault(t['original'],credit)==credit,t['key'])
        if t['author']:
            a=unicodedata.normalize('NFKC',t['author']).strip().casefold()
            tags.add('author:'+a)
        m=re.search(r'^/photos/([^/]+)/',page)
        if m and u.hostname.endswith('flickr.com'):tags.add('flickr:'+m[1])
        for tag in tags:groups[tag][t['side']].append(t['key'])
    return {tag:v for tag,v in groups.items() if len(v)>1}

def main():
    current,sources,fresh=audit()
    doc=read(OUT/'groups.json','766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f')
    pinned(PAGE,doc['page'])
    rows={r['key']:r for r in template(PAGE)[1]['rows']}
    credit='Reports/bugs-house-context-20261123/README.md'
    inputs[credit]='9e50f9819fcbed982d174799c631f3a8d086c4a6b9cdeea4481cb8bbd98cfd51'
    video='D:/MagicMRTraining/bugs-color-sources-20261123/larva-robot.mov.mp4'
    require('Sun、Nose、Kohsaka' in pinned(Path(credit),inputs[credit]).decode('utf8'),credit)
    inputs['larva-robot.mov.mp4']='15b549ac623eb68f398459f5fe43976c879c22c1dedaffd46f9d3774cd00bf65'
    pinned(Path(video),inputs['larva-robot.mov.mp4'])
    evidence=[]
    archive=base/'candidate-labels.zip'
    inputs[archive.as_posix()]='aa0f80a0ea21e8d30490acfb796e30dd471c1ea33f1f583b8c65a7872beba1de'
    with ZipFile(BytesIO(pinned(archive,inputs[archive.as_posix()]))) as z:
        for i,t in enumerate(current):
            if i%30==0:guard()
            k,h=t['key'],t['image']
            r=rows[k]
            require(h==r['image'] and len(r['gt'])==t['boxes'],k)
            data=pinned(Path(url2pathname(urlsplit(r['url']).path)),h)
            label=z.read(t['member'])
            require(sha(label)==t['label'],k)
            verify(label,r)
            if h in sources:
                s=sources[h]
                if s['method'].startswith('crop'):crops(k,s,data)
                if k.startswith('bugs/larva-robot-'):
                    require(s['original']==inputs['larva-robot.mov.mp4'] and s['frame']==int(k[-4:]),k)
                    s.update(author='Sun, Nose, Kohsaka',creditFile=credit)
            else:
                s=fresh[k]
                require(s['image']==h and s['decision']=='development proposal',k)
            evidence.append({**s,**t})
    hits=conflicts(evidence)
    print('overlap',str(hits)[:350])
    require(not hits,'split overlap')
    brief=dict(approved=False,inputs=inputs,history=len(sources),records=len(evidence),
        groupsChecked=['original','image','page','author','flickr account','available photoPage'],overlap=hits,
        versionsPending=[t['key'] for t in evidence if t['license'] in ('cc-by','cc-by-sa')],
        methods=Counter(t['method'] for t in sources.values()),
        licenses=Counter(t['license'].lower() for t in evidence),images=len(set(t['image'] for t in evidence)),
        originals=len(set(t['original'] for t in evidence)),sides=Counter(t['side'] for t in evidence))
    print(brief['methods'],brief['sides'],brief['images'],brief['originals'],len(brief['versionsPending']))
    save(dest/'credits.json',canonical(evidence))
    save(dest/'checks.json',canonical(brief))

if __name__=='__main__':main()
