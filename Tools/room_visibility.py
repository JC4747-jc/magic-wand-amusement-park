"""Development-only visual review of small chair boxes. Indices are zero based."""
from room_label_audit import report, ROOT, digest, json, require, save, canonical, Image, Path
from score_six_boxes import iou, score
from collections import Counter

# Conservative transcription of clearly visible backs in the short-box contact sheets.
backs={0:[3,4],3:[3,4],5:[3,4],6:[1,2,3],7:[1,3],8:[2,3],
       9:[4,5],10:[4,5,6,7],13:[1],20:[1,2],27:[3,4],56:[2,3],
       61:[4,5],67:[3,4,5],68:[3,4,5,6,8],71:[2,3],80:[2],
       82:[1,3],90:[1,2,3],92:[3,4],93:[1,2]}
short_valid={'17860363':{1:'armrest'},'23228287':{2:'back'},
             '458854':{2:'uncertain'},'76375327':{1:'back',2:'back'}}

def read(path,expected):
    require(digest(path)==expected,str(path))
    return json.loads(path.read_bytes())

def matched(row):
    truth=row['truth']
    require(score(row['counts'],truth,row['detections'])==row['counts'],'score')
    available={i for i,(name,_) in enumerate(truth) if name=='chair'}
    for name,conf,box in sorted(row['detections'],key=lambda d:-d[1]):
        if name!='chair':continue
        overlap,index=max(((iou(box,truth[i][1]),i) for i in available),default=(0,None))
        if overlap>=.5:available.remove(index)
    require(len(available)==row['counts']['chair']['fn'],'match')
    return available

def build():
    rows=read(report/'inventory.json','b52ba0dae2c0c022bf5ec7bd0be0f96b4b56f94c62f32177e8ea825cfc018240')['rows']
    mixed=[i for i,r in enumerate(rows) if {'chair','couch'}<={b[0] for b in r['boxes']}]
    require(mixed==[4,12,63,64,66,78,87],'mixed')
    small={(i,j) for i,r in enumerate(rows) for j,b in enumerate(r['boxes']) if b[0]=='chair' and b[4]<=.20}
    clear={(i,j) for i,ids in backs.items() for j in ids}
    require(clear<=small,str(clear-small))
    old=read(report.parent/'indoor-fit-20261219/comparison.json','7ec2f40f83bd86d598b8c6cd4d6237211f72739b248e81551f9f054469777daa')['profiles']['room']['router']['frames']
    new=read(report.parent/'dining-fit-20261219/comparison.json','8649891190fcca335de13cd18826fe3bce0a2367286066f272d09aced7ba6354')['room']['frames']
    require(old.keys()==new.keys() and len(old)==25,'split')
    valid=[]
    totals={}
    for key,row in new.items():
        p=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4/room/valid/images')/(key+'.jpg')
        require(digest(p)==row['image']==old[key]['image'] and row['truth']==old[key]['truth'],key)
        with Image.open(p) as im:h=im.height
        before,after=matched(old[key]),matched(row)
        for j,(name,b) in enumerate(row['truth']):
            if name!='chair':continue
            size=(b[3]-b[1])/h
            group=short_valid[key.split('-')[1]][j] if size<=.20 else 'larger'
            valid.append([key,j,size,group,j not in before,j not in after])
            totals.setdefault(group,Counter()).update(total=1,indoor=int(j not in before),dining=int(j not in after))
    require(len(valid)==28 and sum(x[3]!='larger' for x in valid)==5,'chairs')
    doc=dict(mixed=mixed,short_train=len(small),clear=len(clear),backs=backs,
             other_or_uncertain=sorted(small-clear),valid=valid,groups=totals)
    save(report/'visibility.json',canonical(doc))
    print(len(small),len(clear),sorted(small-clear),totals)
if __name__=='__main__':build()
