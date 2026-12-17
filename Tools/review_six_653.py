"""Append one unassigned two-spider proposal to the local review UI."""
import argparse, json
from pathlib import Path
import review_six_652 as old
from review_six_652 import digest,require,legacy,r1
from check_spider_pair import LABEL,KEY,ROOT,REPORT,DEVPIN,pinned

PAGE=ROOT/'six-review-653.html'
CHECK='fcc44f00beac3442a289537f00ec72183a25f73efafde82ea7bcefef8bd481f9'
ARCHIVE=digest(('review-only:'+DEVPIN+':'+CHECK).encode())

def build():
    data,html=old.build()
    require(digest(html)=='cfb3805fc5f6aa063282316fcfa01c4a5ce3963930be5892b8740a85ed46f694','652 template')
    result=json.loads(pinned(REPORT/'comparison.json',CHECK))
    src=json.loads(pinned(Path('TrainingData/bugs-inat-field-context-20261123-v2.json'),
                     result['manifests']['TrainingData/bugs-inat-field-context-20261123-v2.json']))
    m,=[r for r in src['rows'] if r['key']==KEY]
    image=Path(m['camera_path']).resolve()
    require(image.is_relative_to(ROOT.resolve()) and result['dev']==data['pin']==DEVPIN,'source')
    pinned(image,result['frame'])
    label=pinned(LABEL,result['label'])
    boxes=[]
    for line in label.splitlines():
        c,x,y,w,h=map(float,line.split())
        require(c==1,'class')
        boxes.append(['Spider',[round((x-w/2)*640),round((y-h/2)*480),round((x+w/2)*640),round((y+h/2)*480)]])
    require(len(boxes)==2,'two instances')
    key='bugs/'+KEY
    row=dict(key=key,profile='bugs',batch='pair',split='candidate',source=m['author'],url=image.as_uri(),
             size=[640,480],image=result['frame'],label=result['label'],gt=boxes,pred=[],short=85,fp=0,fn=0)
    data.update(pin=ARCHIVE,previous=DEVPIN,rows=[row]+data['rows'])
    data['notes'][key]=dict(check=True,text='请分别检查上下两只蜘蛛的足端和交叠处。若难以区分个体，请选不确定并备注。此图尚未分集。')
    require(len({r['key'] for r in data['rows']})==653 and sum(len(r['gt']) for r in data['rows'])==771,'coverage')
    head,tail=html.decode().split('const data=',1)
    tail=tail[json.JSONDecoder().raw_decode(tail)[1]:]
    head=head.replace('标注复核 · 652','标注复核 · 652 + 1')
    tail=tail.replace("'interior',true,true","'interior'").replace("let entries=","""el('mode').add(new Option('双蜘蛛 · 未分集','pair',true,true));
let entries=""").replace(" if(m==='interior')",""" if(m==='pair')list=data.rows.filter(r=>(!n||r.profile===n)&&r.batch==='pair');
 if(m==='interior')""")
    tail=tail.replace("old&&r?.batch==='interior'","old&&r?.batch==='pair'").replace('six-review-652.json','six-review-653.json')
    return data,(head+'const data='+json.dumps(data).replace('<',r'\u003c')+tail).encode()

def receive(data,page,paths):
    mapped=dict(data,rows=[dict(r,batch='confusers' if r['key']=='bugs/'+KEY else 'existing') for r in data['rows']])
    report=legacy.intake(mapped,paths)
    report['page_sha256']=digest(page)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipts',nargs='*',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    data,page=build()
    if PAGE.exists():
        require(PAGE.read_bytes()==page,'local page mismatch')
    else:
        with PAGE.open('xb') as f:
            f.write(page)
    report=receive(data,page,args.receipts)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report['counts'],digest(page))



