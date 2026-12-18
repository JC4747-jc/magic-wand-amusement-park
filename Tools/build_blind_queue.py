"""Package the queue locally, stripping all label hints from the reviewer view."""
from collect_six_reserve import root,folder,report,out,sha,require,Path,json,ZipFile,Image,io,guard
from base64 import b64encode
from collections import Counter

def read(p,h):
    raw=Path(p).read_bytes()
    require(sha(raw)==h,p)
    return json.loads(raw)

def build():
    guard()
    plan=read('Reports/six-evaluation-scope-20261218/plan.json','67967adf5b647cb62d43e7c464c1b100ee5c5da7cb3159e50ddcc4730e676b3a')
    lock=read('Reports/six-test-lock-20261218/test.json','69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a')
    new=read(out/'intake.json','1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8')
    extra=read(report/'reserve.json','c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11')
    rows=[]
    def add(key,h,b):
        require(sha(b)==h and key not in plan['excluded'] and h not in plan['excluded_hashes'],key)
        with Image.open(io.BytesIO(b)) as im:
            require(im.format=='JPEG' and im.getexif().get(274,1)==1,key)
            rows.append(dict(key=key,hash=h,size=im.size,src=b64encode(b).decode()))
    with ZipFile(root/'six-active-20261218.zip') as z:
        for r in lock['records']:
            k=r['profile']+'/'+r['id']
            if k in plan['pending_metadata']:add(k,r['image_sha256'],z.read(r['image']))
    require(sorted(x['key'] for x in rows)==sorted(plan['pending_metadata']),'scope')
    for r in new['records']:
        p='plant' if r['boxes'][0][0]==4 else 'room'
        add(p+'/'+r['id'],r['sha256'],(out/p/'images'/(r['id']+'.jpg')).read_bytes())
    for r in extra['records']:
        add(r['key'],r['sha256'],(folder/(r['key'].split('/')[1]+'.jpg')).read_bytes())
    rows.sort(key=lambda x:x['hash'])
    require(len(rows)==len(set(x['hash'] for x in rows))==len(set(x['key'] for x in rows))==92,'unique')
    mapping=[dict(key=r.pop('key'),hash=r['hash'],size=r['size']) for r in rows]
    for x,r in zip(mapping,rows):r['profile']=x['key'].split('/')[0]
    version=sha(json.dumps([mapping,lock['names']],sort_keys=True).encode())
    payload=json.dumps(dict(version=version,rows=rows,names=lock['names']))
    page=Path('Tools/blind_review.html').read_text('utf8').replace('/*QUEUE*/null',payload).encode()
    require(payload.encode() in page,'injection')
    (folder/'review.html').write_bytes(page)
    doc=dict(version=version,html_sha256=sha(page),counts=dict(Counter(x['profile'] for x in rows)),approved=False,mapping=mapping)
    (report/'queue.json').write_text(json.dumps(doc,indent=2),'utf8')
    print(len(page),doc['counts'])
if __name__=='__main__':build()
