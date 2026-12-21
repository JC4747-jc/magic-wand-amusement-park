from pathlib import Path
import hashlib,json,shutil,sys
from PIL import Image

root=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4')
here=Path(__file__).resolve().parent
reports=here.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
paths=[reports/p for p in ['six-history-20261219/credits.json','six-ready-20261219/manifest.json','seven-profiles-20261217/index.json','six-blind-queue-20261218/queue.json','six-blind-queue-20261218/reserve.json','bugs-scale-7773b5fa/scores.json','source-boundary794-20261219/source-tokens.json','six-test-lock-20261218/test.json']]
selected=dict(zip(["statue/commons-11307485","statue/commons-20981178","statue/commons-40226120","statue/commons-52325178","room/occlusion-64672660","room/commons-12798051","room/bunks-7535533"],['bishop holding staff','kneeling stone figure','outstretched arms and candles','outdoor figure among leaves','shelf with small mantel clock','decorative plates over cabinet','dining room with wall plates']))
def prepare(dest):
    credit,six,seven,q,reserve,dev,tokens,lock=map(read,paths)
    assert sha(paths[0])==six['pins']['credits'] and sha(paths[3])==six['pins']['blind']
    assert len(q['mapping'])==92 and len(dev['inputs'])==98
    held=[x for x in credit if x['side']!='train']
    blocked={x['key'] for x in held+q['mapping']+reserve['records']}|set(dev['inputs'])
    protected=[held,q,reserve,dev['inputs'],lock,six['excluded'],[x for x in seven['records'] if x['split']!='train']]
    metadata=json.dumps(protected,ensure_ascii=False).casefold()
    holdtok=set(t for k in blocked for t in tokens['data'].get(k,[]))
    rows=[]
    for key,note in selected.items():
        c,=[x for x in credit if x['key']==key]
        r,=[x for x in six['records'] if x['key']==key]
        assert c['side']==r['side']=='train' and key not in blocked
        assert not set(tokens['data'].get(key,[])) & holdtok
        assert not any(c[k].casefold() in metadata for k in ['image','original','page','author','key'])
        p=root/r['path']
        assert sha(p)==c['image']==six['files'][r['path']]==c['original']
        assert c['image'] not in {x['image'] for x in credit if x['key'].startswith('bugs/')}
        with Image.open(p) as im:
            size=im.size
            im.verify()
        rows.append(dict(key=key,source=r['path'],sha256=c['image'],page=c['page'],author=c['author'],license=c['license'],size=size,review=note,source_token_count=len(tokens['data'].get(key,[])),targets=[]))
    assert len(set(x['sha256'] for x in rows))==7
    dest.mkdir(exist_ok=False)
    for sub in ['images','labels']:(dest/sub).mkdir()
    for item in rows:
        stem=item['key'].replace('/','-')
        img=dest/'images'/(stem+'.jpg')
        label=dest/'labels'/(stem+'.txt')
        shutil.copyfile(root/item['source'],img)
        label.write_bytes(b'')
        assert sha(img)==item['sha256'] and label.stat().st_size==0
    m=dict(classes=['Cockroach','Spider'],scope='training candidates only',approved=False,records=rows,inputs={str(p.relative_to(reports)):sha(p) for p in paths})
    (dest/'negative.json').write_bytes(json.dumps(m,indent=2).encode())
    print(len(rows),sha(dest/'negative.json'))
if __name__=='__main__':prepare(Path(sys.argv[1]))
