"""Review 102 furniture images. Only the 25 validation images have predictions."""
from review_room_scope import ROOT,legacy,pinned,require,digest
from assemble_six_r2 import CLASSES,lab,ZipFile,Path,json,sha,Image,BytesIO
from score_six_boxes import score
from windows_statue_training_policy import RUNS
import sys
PIN='560c8ef1d34cf60ffbd7b03bd08e103016d20d25c906928a11be70b046e46818'
PAGE=ROOT/'room-review-102.html'
REPLAY=ROOT/'artifacts/six-win-compare-replay-bunks-20261218-1/report.json'
RUN='881db69b5031b670252e247eb91d0573fab81e597e50b229ac05ee735522c39e'

def build():
    s=pinned(ROOT/'six-review-654-room.html','6075d3ae242bf5504eab2d4d7f512171dab8983751969fdb5cd92f2ed3e674c4').decode()
    head,tail=s.split('const data=',1)
    old,n=json.JSONDecoder().raw_decode(tail)
    oldrows={r['key']:r for r in old['rows'] if r['profile']=='room'}
    tail=tail[n:]
    head=head.replace('652 + 2','家具 102').replace('新增候选</option>','新增床椅</option>').replace('全部场景','家具').replace('训练集</option>','原训练集</option>')
    tail=tail[:tail.index('for(const [k,v] of Object.entries(titles))')]+"el('mode').value='candidate';\n"+tail[tail.index('let entries='):]
    tail=tail.replace('const old=v.pin===data.previous;', 'const old=false;').replace('six-review-654-room.json','room-review-102.json')
    tail=tail.replace("if(old&&data.roomGroups.revised.includes(k))throw Error();","")
    tail='\n'.join(l for l in tail.split('\n') if 'm.startsWith(' not in l)
    extra=json.loads(pinned(Path('TrainingData/room-bunks-20261218.json'),'9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0'))
    additions={'room/bunks-'+str(r['id']):r for r in extra['records']}
    replay=json.loads(pinned(REPLAY,RUN))
    frames=replay['profiles']['room']['bunks']['frames']
    folder=RUNS.parent/'datasets'/('six-dev-'+PIN[:12])/'room'
    rows=[]
    names=CLASSES['room']
    with ZipFile(BytesIO(pinned(ROOT/'room-dev-bunks-20261218.zip',PIN))) as z:
        for k in sorted(x for x in z.namelist() if '/images/' in x):
            key='room/'+Path(k).stem
            split=k.split('/')[1]
            path=folder/k.split('/',1)[1]
            raw=z.read(k)
            pinned(path,sha(raw))
            labels=z.read(lab(k))
            w,h=Image.open(BytesIO(raw)).size
            gt=[]
            for line in labels.splitlines():
                c,x,y,a,b=map(float,line.split())
                gt.append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
            if key in additions:
                source=additions.pop(key)['author']
                require(split=='train',k)
                split='candidate'
            else:
                r=oldrows.pop(key)
                require(r['image']==sha(raw) and r['label']==sha(labels),key)
                source=r['source']
            pred=[]
            fp=fn=0
            if split=='valid':
                f=frames[k]
                pred=f['detections']
                require(f['image']==sha(raw) and score(names,gt,pred)==f['counts'],k)
                fp=sum(c['fp'] for c in f['counts'].values())
                fn=sum(c['fn'] for c in f['counts'].values())
            rows.append(dict(key=key,source=source,split=split,image=sha(raw),label=sha(labels),gt=gt,
                             pred=pred,fp=fp,fn=fn,profile='room',size=[w,h],url=path.resolve().as_uri()))
    require(not oldrows and not additions and len(rows)==102,'coverage')
    data=dict(pin=PIN,previous='no-previous',rows=rows,notes={})
    return data,(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def receive(data,page,files):
    for f in files:
        require(f.stat().st_size<=8000000 and json.loads(f.read_bytes())['pin']==PIN,'version')
    result=legacy.intake(data,files)
    result['page_sha256']=digest(page)
    return result

if __name__=='__main__':
    data,page=build()
    report=receive(data,page,list(map(Path,sys.argv[1:])))
    if not PAGE.exists():PAGE.write_bytes(page)
    require(PAGE.read_bytes()==page,'page drift')
    print(report['counts'],digest(page))
