"""Build a local pet review page and check exported receipts against the point audit."""
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname
from hashlib import sha256
import json, sys
from intake_six_review import intake, require

ROOT=Path('.codex-tmp/yolo-training')
PAGE=ROOT/'pet-points-review.html'
PIN='ffd48d1ecc0ac127af52214889634a2c5c455088231ddd18408b8dad9dd6a2ca'

def digest(raw):
    return sha256(raw).hexdigest()

def build():
    audit=Path('Reports/pet-scope-20261218/audit.json').read_bytes()
    raw=(ROOT/'six-review-654.html').read_bytes()
    require(digest(audit)==PIN and digest(raw)=='12863ccc9c5a881b06cc6d31d8ea6915a7b8a1b334e7e913821fb97137bf1733','inputs')
    base=json.JSONDecoder().raw_decode(raw.decode().split('const data=',1)[1])[0]
    rows={r['key']:r for r in base['rows'] if r['profile']=='pet'}
    data=dict(pin=PIN,rows=[],notes={})
    hints={5:'留意眼部反光',9:'留意眼部反光',39:'核对金属网与鼻尖的间距',92:'左下边缘是否有可辨认的动物？',104:'注意毛绒玩具',109:'核对暗处的动物与眼位'}
    for rec in json.loads(audit)['records']:
        r=rows.pop('pet/'+rec['key'])
        boxes=[[a,*map(round,b)] for a,b in r['gt']]
        require(boxes==rec['boxes'] and all(r[k]==rec[k] for k in ('image','label','size')),r['key'])
        url=urlsplit(r['url'])
        require(url.scheme=='file' and not url.netloc and digest(Path(url2pathname(url.path)).read_bytes())==r['image'],'photo')
        r.update(points=rec['points'],proposed=rec['proposed'],label=digest(json.dumps([r['label'],rec['points']]).encode()))
        if rec['index'] in hints:
            data['notes'][r['key']]=dict(check=True,text=hints[rec['index']])
        data['rows'].append(r)
    require(not rows,'extra rows')
    s=Path('Tools/six_review.html').read_text(encoding='utf8')
    modes=dict(proposed='新增点位',points='全部有点照片',mixed='猫狗同框',occlusion='遮挡候选',empty='空标注',all='全部照片',pending='待复核',fix='需修订')
    options=''.join(f'<option value="{k}">{v}</option>' for k,v in modes.items())
    s=s[:s.index('<select id="mode"')]+'<select id="mode" aria-label="范围">'+options+'</select>'+s[s.index('<select id="jump"'):]
    s=s[:s.index('const titles=')]+"el('profile').replaceChildren(new Option('猫狗',''));\n"+s[s.index('let entries='):]
    s=s.replace(" if(m==='check')",""" if(m==='points')list=data.rows.filter(r=>r.points.some(Boolean));
 if(m==='proposed')list=data.rows.filter(r=>r.proposed);
 if(m==='mixed')list=data.rows.filter(r=>new Set(r.gt.map(b=>b[0])).size===2);
 if(m==='empty')list=data.rows.filter(r=>!r.gt.length);
 if(m==='check')""")
    s=s.replace('标注复核','宠物定位复核').replace('>预测','>定位点').replace('six-review.json','pet-points-review.json')
    s=s.replace('训练图和新增候选仅显示标注。','黄圈为鼻尖，绿圈和橙圈分别为画面左眼和右眼。看不清可留空，复核时同时检查框和点。')
    s=s[:s.index(" el('numbers').textContent=")]+""" el('numbers').textContent=r.gt.length+' 框 · '+(r.proposed?'新增候选':r.points.some(Boolean)?'已有点位':'仅核框')+' · '+r.split;
 for(const type of ['gt']){
"""+s[s.index('  if(!el(type).checked)'):]
    s=s.replace("   line.setAttribute('aria-pressed','false');","""   if(el('pred').checked&&r.points[i])r.points[i].forEach(([cx,cy],j)=>pair.push(add('circle',{cx,cy,r:Math.max(3,Math.max(w,h)*.006),fill:'none',stroke:['#ffed50','#72ff51','#ff8933'][j],'stroke-width':2,'vector-effect':'non-scaling-stroke'})));
   line.setAttribute('aria-pressed','false');""").replace("'rect,text'","'rect,text,circle'")
    return data,s.replace('/*DATA*/',json.dumps(data).replace('<','\\u003c')).encode()

def receive(data,page,files):
    result=intake(dict(data,previous=PIN),files)
    result['page_sha256']=digest(page)
    return result

if __name__=='__main__':
    data,page=build()
    report=receive(data,page,list(map(Path,sys.argv[1:])))
    PAGE.write_bytes(page)
    print(report['page_sha256'],report['counts'])

