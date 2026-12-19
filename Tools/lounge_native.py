"""Pair higher-resolution Commons renditions with existing lounge targets."""
from sofa_field import root,Path,pinned,json,require,canonical,save,guard,download,time,Image,BytesIO,sha,sys
base=root/'lounge-20261219'
out=Path('Reports/lounge-20261219')
ids=[78836084,39268571,83777134,121494099]
def build(fetch=False):
    src='a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1'
    doc=json.loads(pinned(out/'binding.json',src))
    records=[]
    for i in ids:
        guard()
        r,=[v for v in doc['records'] if v['source']['id']==i]
        u=r['source']['url']
        require('/500px-' in u and u.startswith('https://thumb.wikimedia.org/'),i)
        url=u.replace('/500px-','/960px-')
        f=base/f'read-{i}.jpg'
        if not f.exists() and fetch:
            time.sleep(3)
            save(f,download(url,800000))
        raw=f.read_bytes()
        if i==78836084:require(sha(raw)==doc['zoom'],i)
        im=Image.open(BytesIO(raw))
        w,h=im.size
        a,b=r['size']
        require(w==960 and abs(h-b*w/a)<=1 and im.format=='JPEG' and im.getexif().get(274,1)==1,i)
        im.load()
        pinned(base/f'{i}.jpg',r['sha256'])
        gt=[[n,[round(x*w/a),round(y*h/b),round(X*w/a),round(Y*h/b)]] for n,(x,y,X,Y) in r['gt']]
        records.append(dict(key=str(i),profile='room',local=f.relative_to(root).as_posix(),url=url,image=sha(raw),size=[w,h],bytes=len(raw),original=r['sha256'],gt=gt))
        print(i,w,h,len(raw))
    data=canonical(dict(source=src,records=records,classes=doc['classes'],training_approved=False,independent_test=False))
    save(out/'native960.json',data)
    print(sha(data))
if __name__=='__main__':build(sys.argv[1:]==['--fetch'])
