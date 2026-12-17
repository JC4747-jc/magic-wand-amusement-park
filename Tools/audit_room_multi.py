from assemble_six_r2 import Path, ROOT, ZipFile, Image, BytesIO, json, sha, digest, lab, CLASSES, Counter, require
from score_six_boxes import score,iou
from itertools import combinations
from collections import defaultdict
from PIL import ImageDraw
import sys
sys.path.insert(0,'object-detection-demo')
from scene_protocol import suppress_overlaps
run='six-win-compare-replay-room-multi-20261218-1'
file=ROOT/'artifacts'/run/'report.json'
multi=json.loads(file.read_bytes())
from prepare_room_bunks import save,PROBE
from review_room_bunks import PIN,RUN
out=Path('Reports/room-multi-20261218')
archive=ROOT/'room-dev-bunks-20261218.zip'
valid=Path('Reports/room-bunks-fit-20261218/replay.json')
older=ROOT/'artifacts/six-win-compare-replay-overlap-r2-20261218-2/report.json'
lock=Path('Reports/overlap-stress-20261218/replay.json')
monitor=Path('Reports')/run/'resources.json'
names=CLASSES['room']
def read(p,h):
    require(digest(p)==h,p)
    return json.loads(p.read_bytes())

def matches(gt,pred,ids,threshold=.5):
    free=set(range(len(gt)))
    hits={}
    for j in sorted(ids,key=lambda i:-pred[i][1]):
        c,v,b=pred[j]
        q,n=max(((iou(b,gt[t][1]),t) for t in free if gt[t][0]==c),default=(0,None))
        if q>=threshold:
            hits[n]=j
            free.remove(n)
    return hits

def compare(gt,f,labels):
    pred=f['detections']
    boxes=[dict(index=i,x1=x,y1=y,x2=X,y2=Y,confidence=v,**{'class':c}) for i,(c,v,(x,y,X,Y)) in enumerate(pred)]
    ids=[b['index'] for b in suppress_overlaps(boxes,labels)]
    kept=[pred[i] for i in ids]
    hits=matches(gt,pred,ids)
    counts=score(names,gt,kept)
    if f['split']=='pair_only':
        for c in counts.values():del c['fp']
    if not labels:require(counts==f['counts'],'replay score drift')
    total=Counter(tp=0,fn=0)
    for c in counts.values():total.update(c)
    require(total['tp']==len(hits),'assignment')
    return total,hits,sorted(set(range(len(pred)))-set(ids))

def tile(raw,key,gt,f,drop):
    im=Image.open(BytesIO(raw)).convert('RGB')
    im.thumbnail((340,240))
    row=Image.new('RGB',(1020,268),'#18202b')
    w,h=Image.open(BytesIO(raw)).size
    for i,title in enumerate([key,'before / red = suppressed','after class NMS']):
        pic=im.copy()
        dr=ImageDraw.Draw(pic)
        for j,item in enumerate(gt if not i else f['detections']):
            if i==2 and j in drop:continue
            b=[v*s/d for v,s,d in zip(item[-1],pic.size*2,(w,h)*2)]
            color='red' if i and j in drop else ['cyan','orange','lime','yellow'][j%4]
            dr.rectangle(b,outline=color,width=2)
            dr.text((b[0]+1,b[1]+1),str(j),fill=color,stroke_width=1,stroke_fill='black')
        row.paste(pic,(i*340,25))
        ImageDraw.Draw(row).text((i*340+5,4),title,fill='white')
    return row

def main():
    require(digest(file)=='c689e06a3832eb8d3b6bc730f287ef2de93a11daa6a6b7e49297859e23bfb820','run')
    mon=json.loads(monitor.read_bytes())
    require(mon['exitCode']==0 and not mon['guardStop'] and multi['status']=='COMPARED_DEVELOPMENT_ONLY','guard')
    require(mon['runnerSha256']==multi['runner']==digest(Path('Tools/replay_room_multi.py')),'runner')
    require(mon['launcherSha256']==digest(Path('Tools/replay_room_multi_bounded.ps1')),'launcher')
    require(digest(archive)==PIN==multi['archive'],'archive')
    val=read(valid,RUN)
    old=read(older,'2a888689253a28877650e92f949250605a3ee1afc8b9c334a55379f1f59cfe92')
    paired=read(lock,'ef348c7e1330caab358e31c6f442dbdf21a96960907a68af8fa79c1f2f001a6a')
    for data in [val,old,paired]:
        require(all(data[k]==multi[k] for k in ('inputs','settings','torch','ultralytics')), 'config')
    for k,h in multi['inputs'].items():
        require(digest(Path('Tools' if k=='score_six_boxes.py' else 'object-detection-demo')/k)==h,k)
    probes=read(PROBE,val['manifest'])
    truth={}
    raw={}
    with ZipFile(archive) as z:
        for k in z.namelist():
            if '/images/' not in k:continue
            lines=z.read(lab(k)).splitlines()
            if '/train/' in k and max(Counter(l.split()[0] for l in lines).values(),default=0)<2:continue
            raw[k]=z.read(k)
            w,h=Image.open(BytesIO(raw[k])).size
            truth[k]=[]
            for line in lines:
                c,x,y,a,b=map(float,line.split())
                truth[k].append([names[int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
    for r in probes['records']:
        if r['profile']=='room':
            k=str(r['id'])
            truth[k]=[[c,b] for c,*b in r['boxes']]
            raw[k]=Path(r['path']).read_bytes()
    require(len(truth)==59,'inputs')
    stats={}
    events=[]
    strict=[]
    tiles=[]
    for mode,source in [('public',old),('r2',val),('bunks',val)]:
        part=multi['profiles']['room'][mode]
        test=source['profiles']['room'][mode]
        require(part['sha256']==test['sha256'],'model')
        frames=dict(part['frames'])
        frames.update({k:f for k,f in test['frames'].items() if f['split']!='train'})
        if mode=='public':
            pub=paired['profiles']['room'][mode]
            require(pub['sha256']==part['sha256'],'public')
            frames.update(pub['frames'])
        require(set(frames)==set(truth) and len(part['frames'])==29,'coverage')
        summary=stats[mode]=defaultdict(lambda:defaultdict(Counter))
        for k,f in frames.items():
            require(f['image']==sha(raw[k]),k)
            side=f['split']
            gt=truth[k]
            total,hits,_=compare(gt,f,[])
            summary[side]['raw'].update(total)
            for label,classes in [('all',names),('beds',['bed'])]:
                counts,after,drop=compare(gt,f,classes)
                summary[side][label].update(counts)
                if not drop:continue
                pred=f['detections']
                tight=matches(gt,pred,range(len(pred)),.75)
                post=matches(gt,pred,[j for j in range(len(pred)) if j not in drop],.75)
                if tight.keys()!=post.keys():
                    strict.append(dict(mode=mode,key=k,rule=label,lost=sorted(tight.keys()-post.keys()),
                                       gained=sorted(post.keys()-tight.keys())))
                lost=sorted(set(hits)-set(after))
                events.append(dict(mode=mode,key=k,split=side,rule=label,drop=drop,lost=lost,
                                   gained=sorted(set(after)-set(hits)),before=hits,after=after))
                if label=='all':
                    tiles.append(tile(raw[k],mode+' '+Path(k).stem,gt,f,drop))
    folder=ROOT/'room-multi-review'
    folder.mkdir(exist_ok=True)
    for i in range(0,len(tiles),3):
        sheet=Image.new('RGB',(1020,268*min(3,len(tiles)-i)))
        for j,t in enumerate(tiles[i:i+3]):sheet.paste(t,(0,j*268))
        sheet.save(folder/f'{i//3}.jpg',quality=94)
    results=dict(stats=stats,changes=events,pins={p.as_posix():digest(p) for p in [file,monitor,archive,valid,older,lock,PROBE]},
                 images=len(truth),tiles=len(tiles),deployment=False,independent_review=False)
    save(out/'audit.json',json.dumps(results,indent=2,sort_keys=True).encode()+b'\n')
    save(out/'iou75-changes.json',json.dumps(strict,indent=2,sort_keys=True).encode()+b'\n')
    save(out/'multi.json',file.read_bytes())
    save(out/'resources.json',monitor.read_bytes())
    print(digest(out/'audit.json'),len(tiles))
    for e in events:
        if e['lost']:print(e['mode'],e['rule'],e['key'],e['lost'])

if __name__=='__main__':main()
