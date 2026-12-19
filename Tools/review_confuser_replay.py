"""Attach read-only diagnostic layers to the existing 700-item annotation queue."""
from review_bug_confusers import PAGE as BASE,ROOT,template,digest,require,save,json,Path,canonical
from acquire_bug_confusers import pinned
SRC=Path('Reports/six-win-compare-confusers-20261219-1')
OUT=Path('Reports/bug-replay-review-20261219')
PAGE=ROOT/'six-review-replay-700.html'

def build():
    require(digest(BASE)=='fa3116f9786adfa67a5c43c446f5ce35e162c01a5a7fd6fa47a962d04cc1e54c','page')
    h,d,t=template(BASE)
    raw=json.loads(pinned(SRC/'comparison.json','c3ed6d640c8e067df5a4ae0b90d795dd862ae0ae25ce39309128c0b67868c1ad'))
    scores=json.loads(pinned(SRC/'score.json','8ea13efd2871260a39e0100f2eaafbc05179f78ed92326333513ffcb3c7c40a3'))
    replay={}
    focus=[]
    for r,x,c in zip(d['rows'][686:],raw['rows'],scores['cases'],strict=True):
        require(r['key']=='bugs/'+x['key']=='bugs/'+c['key'] and r['image']==x['image'],'identity')
        require(r['gt']==[[k,list(map(round,b))] for k,b in x['gt']],r['key'])
        peer=c.get('similarityReview')
        if peer:require(peer['peer']==d['rows'][271]['key'] and peer['peerImage']==d['rows'][271]['image'],'pair')
        priority=bool(peer or any(v['fp'] or v['fn'] for v in c['default'].values()))
        if priority:focus.append(x['index'])
        replay[r['key']]=dict(raw=x['raw'],low=x['low'],priority=priority,peer=bool(peer))
    require(focus==[4,7,8,10,12],'triage')
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=patch(h,'<option value="newbugs">','<option value="focus">虫类优先复核 · 5 张</option><option value="newbugs">')
    h=patch(h,'<div id="boxes">','''<div id="layers" hidden>
<select id="layer" aria-label="回放图层"><option value="">先记录判断，再看回放</option>
<option value="raw">默认预测 · 0.399</option><option value="low">低门槛预测 · 0.05</option></select>
<button id="peer" hidden>对照相似图</button><small id="legend" style="display:block"></small></div>
<div id="boxes">''')
    h=patch(h,'</main>','''</main><dialog id="pair" style="background:#1a232d;color:white;border:1px solid #405363;border-radius:14px;width:min(96vw,1300px)">
<form method="dialog" style="float:right"><button>关闭</button></form><b>相似图对照 · 只读</b>
<p>左侧为当前候选，右侧为训练侧旧图。请在备注中记录是否重复。</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"><img id="left" width="100%" alt="候选图"><img id="right" width="100%" alt="训练侧旧图"></div>
<small id="pairKeys"></small></dialog>''')
    t=patch(t,'function filter(){','const replay='+json.dumps(replay)+';\n'+"""
const layer=el('layer');
function unlock(){
 const r=list[idx], v=entries[r?.key];
 layer.disabled=!(r&&v&&v.image===r.image&&v.label===r.label&&['ok','fix','unsure'].includes(v.decision));
 layer.options[0].textContent=layer.disabled?'先记录判断，再看回放':'仅看候选标注';
 el('peer').hidden=layer.disabled||!replay[r?.key]?.peer
}
layer.onchange=()=>draw(true);
el('peer').onclick=()=>{
 const r=list[idx], other=data.rows[271];
 if(layer.disabled||!replay[r.key]?.peer)return;
 el('left').src=r.url;el('right').src=other.url;
 el('pairKeys').textContent=r.key+'　／　'+other.key;
 el('pair').showModal()
};
function filter(){""")
    t=patch(t,"m==='all'||","m==='all'||(m==='focus'&&replay[r.key]?.priority)||")
    t=patch(t,'if(!r)return;',"""const info=replay[r?.key];
 el('layers').hidden=!info;
 unlock();
 if(keep!==true||layer.disabled||!info)layer.value='';
 const preview=layer.value?info[layer.value]:null;
 el('legend').textContent=preview?'只读回放 · '+preview.length+' 个预测框，返回候选标注后可编辑。':'';
 if(preview)el('decision').disabled=el('note').disabled=true;
 if(!r)return;""")
    t=patch(t,'if(!el(type).checked)continue;',"""if(type==='pred'?!preview:!el(type).checked)continue;""")
    t=patch(t,"(oldView&&type==='gt'?r.before:r[type])","(type==='pred'?preview:oldView?r.before:r.gt)")
    t=patch(t,';persist()};',';persist();unlock()};')
    t=patch(t,'onkeydown=e=>{','onkeydown=e=>{if(el("pair").open)return;')
    t=patch(t,'six-review-confusers-700.json','six-review-replay-700.json')
    return (h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
if __name__=='__main__':
    save(PAGE,build())
    require(template(PAGE)[1]==template(BASE)[1],'annotation data')
    print(digest(PAGE))
