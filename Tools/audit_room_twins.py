"""Compare fixed post-filtering on new real twin beds, without tuning on them."""
from prepare_room_twins import ARCHIVE,OUT,SRC,LOCK,ROOT,save
from assemble_six_r2 import Path,ZipFile,Image,BytesIO,CLASSES,lab,digest,sha,require,Counter,json
from audit_room_multi import matches,compare,read,tile
from score_six_boxes import iou
from collections import defaultdict

run='six-win-compare-replay-room-twins-20261218-1'
file=ROOT/'artifacts'/run/'report.json'
monitor=Path('Reports')/run/'resources.json'

def main():
    report=read(file,'c63f94b105002b6c1e331453dc812014580d2cca5dafd1a22eedea283153764b')
    mon=json.loads(monitor.read_bytes())
    require(mon['exitCode']==0 and not mon['guardStop'] and report['status']=='COMPARED_DEVELOPMENT_ONLY','guard')
    require(mon['runnerSha256']==report['runner']==digest(Path('Tools/replay_room_twins.py')),'runner')
    require(mon['launcherSha256']==digest(Path('Tools/replay_room_twins_bounded.ps1')),'launcher')
    lock=read(OUT/'lock.json','d20a01778b0935253a3739ea4f4cd89d3066a3516b34dde2b12334f0b6005607')
    require(digest(ARCHIVE)==report['archive']==lock['archive'],'archive')
    prev=read(Path('Reports/room-multi-20261218/multi.json'),'c689e06a3832eb8d3b6bc730f287ef2de93a11daa6a6b7e49297859e23bfb820')
    for k in ['inputs','settings','torch','ultralytics','fits']:
        require(prev[k]==report[k],k)
    for k,h in report['inputs'].items():
        require(digest(Path('Tools' if k=='score_six_boxes.py' else 'object-detection-demo')/k)==h,k)
    stats=defaultdict(lambda:defaultdict(Counter))
    records=[]
    folder=ROOT/'room-twin-20261218'
    with ZipFile(ARCHIVE) as z:
        for r in read(SRC,LOCK)['records']:
            k='room/probe/images/commons-'+str(r['id'])+'.jpg'
            raw=z.read(k)
            w,h=r['size']
            gt=[]
            for line in z.read(lab(k)).splitlines():
                c,x,y,a,b=map(float,line.split())
                gt.append([CLASSES['room'][int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
            require([c for c,b in gt][:2]==['bed','bed'],k)
            sheet=Image.new('RGB',(1020,804))
            for j,mode in enumerate(['public','r2','bunks']):
                part=report['profiles']['room'][mode]
                require(prev['profiles']['room'][mode]['sha256']==part['sha256'] and len(part['frames'])==8,mode)
                f=part['frames'][k]
                require(f['split']=='probe' and f['image']==sha(raw)==r['sha256'],k)
                pred=f['detections']
                row=dict(key=k,mode=mode,pair_iou=iou(gt[0][1],gt[1][1]))
                for rule,classes in [('raw',[]),('beds',['bed'])]:
                    counts,hits,drop=compare(gt,f,classes)
                    ids=[i for i in range(len(pred)) if i not in drop]
                    strict=matches(gt,pred,ids,.75)
                    bed=sum(pred[i][0]=='bed' for i in ids)
                    tp=len({0,1}&hits.keys())
                    tight=len({0,1}&strict.keys())
                    require(tp==counts['tp'] and bed==counts['tp']+counts['fp'],'unexpected non-bed detections')
                    stats[mode][rule].update(tp=tp,fp=bed-tp,fn=2-tp,both=int(tp==2),
                        exact_pair=int(tp==2 and bed==2),strict=tight,strict_both=int(tight==2))
                    row[rule]=dict(matches=hits,strict=strict,drop=drop)
                records.append(row)
                sheet.paste(tile(raw,mode+' '+str(r['id']),gt,f,drop),(0,268*j))
            sheet.save(folder/('audit-'+str(r['id'])+'.jpg'),quality=94)
    result=dict(stats=stats,frames=records,run=digest(file),lock=digest(OUT/'lock.json'),
                dependencies={p:digest(Path('Tools')/p) for p in ['audit_room_multi.py','score_six_boxes.py']},
                deployment=False,independent_review=False)
    save(OUT/'scores.json',json.dumps(result,indent=2,sort_keys=True).encode()+b'\n')
    save(OUT/'replay.json',file.read_bytes())
    save(OUT/'resources.json',monitor.read_bytes())
    print(digest(OUT/'scores.json'))
    for m,v in stats.items():print(m,dict(v))
    for r in records:
        if r['beds']['drop']:print(r['mode'],r['key'],r['raw']['matches'],r['beds']['matches'])

if __name__=='__main__':main()
