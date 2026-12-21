"""Build an offline four-frame inspection page from verified Unity captures."""
from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parent
ev=json.loads((d/'evidence.json').read_bytes())
assert len(ev['details'])==28
for item in ev['details']:
 for f in item['samples']:
  assert hashlib.sha256((d/f['file']).read_bytes()).hexdigest()==f['sha256']
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>魔法乐园 · 动画逐帧对照</title>
<style>
*{box-sizing:border-box}body{background:#10141c;color:#eff4fb;max-width:1310px;margin:auto;padding:24px;font:16px/1.6 system-ui}
header,nav,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between}h1{font-size:23px;margin:0}small,p{color:#b4bfd1}button,select{background:#232d40;color:inherit;border:1px solid #46536a;font:inherit;padding:7px 13px;border-radius:8px;cursor:pointer}
[aria-pressed=true]{background:#89e3d0;color:#0e2530;border-color:transparent}
main{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:16px 0}figure{margin:0;background:#070c13;border-radius:10px;overflow:hidden}img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain}figcaption{display:flex;justify-content:space-between;padding:7px 14px;background:#1e2635}a{color:#95e9d5}
@media(max-width:730px){main{grid-template-columns:1fr}body{padding:12px}}
</style>
<header><h1>魔法乐园 · 动画逐帧对照</h1><small>Unity 编辑器 / 模拟手势 / 28 项</small></header>
<p>每项展示同一次施法的四张截图。点击查看原图。各动作依次执行，前一招的状态可能保留。打火机四项暂停。</p>
<nav><select id="scene" aria-label="场景"></select><span id="tabs"></span></nav>
<h2 id="title"></h2><main></main>
<footer><a href="matrix.csv">逐项记录</a> · <a href="timeline.tsv">采样帧号与时间</a> · <small>未接入真实相机或头显。图像差异可能含环境运动。</small></footer>
<script>
const rows=DATA,scene=document.querySelector('#scene'),tabs=document.querySelector('#tabs');
let idx=12;
for(let i=0;i<28;i+=4)scene.add(new Option(rows[i].label,i));
scene.onchange=()=>show(+scene.value+idx%4);
function show(n){
 idx=n;let r=rows[n],base=n-n%4;scene.value=base;tabs.replaceChildren();
 rows.slice(base,base+4).forEach((item,j)=>{
 const b=document.createElement('button');b.textContent=item.key+' · '+item.effect;
 b.setAttribute('aria-pressed',n===base+j);b.onclick=()=>show(base+j);tabs.append(b);
 });
 document.querySelector('#title').textContent=r.gesture+'　'+r.effect;
 document.querySelector('main').innerHTML=r.samples.map((s,i)=>'<figure><a href="'+s.file+'"><img src="'+s.file+'" alt="'+r.effect+' '+s.frame+'"></a><figcaption>'+['施法前','触发初期','效果展示','后续状态'][i]+'<small>第 '+s.frame+' 帧'+(i?'　+'+s.age.toFixed(2)+' 秒':'')+'</small></figcaption></figure>').join('');
}
show(idx)
</script></html>"""
(d/'index.html').write_text(page.replace('DATA',json.dumps(ev['details'],ensure_ascii=False)),encoding='utf-8',newline='\n')
