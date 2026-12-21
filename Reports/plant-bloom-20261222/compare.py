from pathlib import Path
import hashlib,json,base64
root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')
dest=Path(__file__).resolve().parent
data=[]
for report in [dest.parent/'plant-reentry-20261222',dest]:
    proof=json.loads((report/'warm-checks.json').read_bytes())
    src=root/('park-plant-chain-checks-'+report.name+'-warm')
    frames=[]
    for i in range(20):
        name=f'flower-flow-{i:02}.png'
        raw=(src/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==proof['hashes'][name]
        frames.append('data:image/png;base64,'+base64.b64encode(raw).decode())
    assert len(set(frames))>=18
    data.append(frames)
page="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>粒子花 · 双盆回放</title>
<style>
body{margin:6vh auto;background:#10131b;color:#faf5ea;font:16px/1.55 system-ui;width:min(95%,840px)}
h1{font-size:clamp(22px,4vw,33px);font-weight:550;margin:.2em 0}small,footer{color:#afbfca}section,nav{display:flex;gap:12px;align-items:center}figure{margin:18px 0;width:50%}img{width:100%;border-radius:12px}figcaption{text-align:center}input{flex:1;min-width:50px;accent-color:#79ead1}button{padding:8px 15px;border:none;border-radius:7px;background:#79ead1;color:#132839;font:inherit}output{font-variant-numeric:tabular-nums}footer{margin-top:20px;font-size:14px}
</style><small>魔法乐园　/　植物　/　手势 D</small><h1>粒子花的散开与重聚</h1>
<section><figure><img id="old" alt="原版"><figcaption>原版</figcaption></figure><figure><img id="fresh" alt="新版"><figcaption>新版</figcaption></figure></section>
<nav><button id="play">播放</button><input aria-label="回放帧" type="range" min="0" max="19" value="0" id="seek"><output id="stamp"></output></nav>
<footer>两次 Unity 编辑器回放，使用相同的双目样本与模拟手势。每帧推进 50 毫秒，拖动滑块可逐帧查看。播放速度不代表头显帧率。</footer>
<script>
const frames=DATA,el=id=>document.getElementById(id),btn=el('play'),slider=el('seek');
let timer;
function draw(i){slider.value=i;el('old').src=frames[0][i];el('fresh').src=frames[1][i];el('stamp').value=(i*.05).toFixed(2)+' s'}
function stop(){clearInterval(timer);timer=null;btn.textContent='播放'}
slider.oninput=()=>{stop();draw(+slider.value)};
btn.onclick=()=>{if(timer)return stop();btn.textContent='暂停';timer=setInterval(()=>draw((+slider.value+1)%20),50)};
draw(0)
</script></html>"""
(dest/'compare.html').write_bytes(page.replace('DATA',json.dumps(data)).encode())
