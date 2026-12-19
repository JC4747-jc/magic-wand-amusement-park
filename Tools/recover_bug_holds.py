"""Second look at development photos only. No split assignment or approval."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json
from bug_review import audit, canonical, sha, require, package, folder, reports, save, validate

source='bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802'
dest=reports/'bugs-recovery-20261219'
# xyxy, visible pixels on the 640 x 480 letterboxed frame.
boxes={
    611208933:('Spider',[140,57,466,361],'上方细足沿折点上伸，粗暗块为投影。左侧足按照片边缘截断。'),
    694796954:('Cockroach',[273,186,357,261],'管内一只，计入背侧上伸和右后侧细足，排除向左两条长触角及管壁反光。'),
    224690670:('Cockroach',[195,175,519,454],'正面特写，计入右上弯足和右下接触指面的足端。触角与水滴不计，下缘截至有效画幅。'),
    732491969:('Spider',[263,181,323,232],'苔藓上可辨一只蓝纹跳蛛，左伸足及白色前足可见，周围未辨出第二个躯体。'),
    633849919:('Spider',[103,0,616,437],'前足截在顶边，右侧最长足伸至木缝外，左下足端靠近断木边。'),
    650550391:('Spider',[192,122,370,337],'木缝内一只，足端在水滴上方及右侧木面，排除向画面左方延伸的网丝。'),
    667283278:('Spider',[208,165,432,340],'一只斑足蜘蛛，下左黑色轮廓随足形重复，为投影。左缘按浅色横足取界。'),
}
holds={
    657558731:'中央刺下和右上掌片各有黑色区域，右上无法确认是否另一只跳蛛。',
    120071544:'双蛛相向，左上及下方的长足跨越对方，无法逐足归属。',
    675745619:'上下两只金色蜘蛛相叠，右下足端交混，无法分别取外界。',
    224690710:'右侧可分出一只，左侧草丛内多个躯体相接，不能只标右侧。',
    441552068:'背部另有眼点与折叠足，无法分清上方小个体的足界。',
    307431290:'逆光网面右上还有虚焦轮廓，无法确认第二只的范围。',
    383464644:'两只躯体可辨，右下足束交叠并伸入遮挡区，归属不清。',
    682474071:'碎石上两只黑白斑蟑螂交叠，足端无法按个体分配。',
    345889627:'墙角两只腹部朝向不同，横向长足几乎完全重合。',
    15132619:'树上若虫聚成多层，上沿截断，不能逐只清点。',
    705031899:'中间一只清楚，左叶卷内疑有足部，无法确定独立个体。',
    544275743:'砖缝旁有多组细足和重影，无法确认中心个体数。',
    15667287:'树皮上黑色若虫密集堆叠，躯干边界不完整。',
}

def build():
    data=audit()
    require(sha(canonical(data))==source,'changed queue')
    keys={r['key'] for r in data['records'] if r['kind']=='hold' and not r['prior']}
    require(not boxes.keys() & holds.keys() and keys=={'inat-photo-'+str(i) for i in {*boxes,*holds}},'coverage')
    edits={'inat-photo-'+str(i):dict(action='revise',boxes=[[c,b]],note=n) for i,(c,b,n) in boxes.items()}
    edits.update({'inat-photo-'+str(i):dict(action='hold',boxes=[],note=n) for i,n in holds.items()})
    doc=dict(source=source,edits=edits)
    require(validate(doc,data)==20,'edit count')
    blob=package(doc,data)
    expected={'bugs/labels/'+k+'.txt' for k,e in edits.items() if e['action']=='revise'}
    with ZipFile(BytesIO(blob)) as z:
        require(sorted(z.namelist())==sorted(expected|{'manifest.json'}) and not z.testzip(),'archive')
        info=json.loads(z.read('manifest.json'))
        require(not info['training_approved'] and not info['independent_review_verified'] and info['split'] is None,'scope')
    def js(obj):
        return json.dumps(obj,ensure_ascii=False).replace('<',r'\u003c')
    template=Path('Tools/bug_review.html').read_text(encoding='utf8')
    view=template.replace('/*DATA*/null',js(dict(source=source,items=data['records'])))
    view=view.replace("if(f==='all'", "if((f==='recovered'&&initial.has(r.key))||f==='all'")
    view=view.replace('\nrefresh()\n',"""
Object.assign(edits,"""+js(edits)+""")
const initial=new Set(Object.keys(edits).filter(k=>edits[k].action==='revise'))
el('filter').add(new Option('候选补标 7','recovered'))
el('filter').value=filter='recovered'
refresh()
""")
    dest.mkdir(exist_ok=True)
    folder.mkdir(exist_ok=True)
    save(dest/'proposals.json',canonical(doc))
    save(dest/'labels.zip',blob)
    save(folder/'recovery.html',view.encode())
    print(sha(blob),sha(view.encode()),len(expected))

if __name__=='__main__':
    build()
