import json,base64,io,hashlib,statistics
from pathlib import Path
from PIL import Image
d=Path(__file__).resolve().parent
def load(folder):
 e=json.loads((folder/'evidence.json').read_bytes())
 data=(folder/'motion.html').read_bytes()
 assert hashlib.sha256(data).hexdigest()==e['motion']['player']
 clips=json.JSONDecoder().raw_decode(data.decode().split('const clips=',1)[1])[0]
 assert list(e['motion']['frames'].values())==[hashlib.sha256(base64.b64decode(x[2])).hexdigest() for clip in clips for x in clip]
 return [clips[i][-1] for i in [3,0,1,2]]+[max(clips[4],key=lambda x:x[1]),clips[4][-1]]
def measure(frame):
 im=Image.open(io.BytesIO(base64.b64decode(frame[2])))
 rgb=[im.getpixel((x,y))[:3] for y in range(145,235) for x in range(462,590)]
 lit=[c for c in rgb if max(c)>15]
 assert len(lit)>100
 return dict(time=frame[0],value=frame[1],pixels=len(lit),mean=[round(statistics.mean(a),2) for a in zip(*lit)],luma=round(statistics.mean(.2126*r+.7152*g+.0722*b for r,g,b in lit),2))
base=load(d.parent/'tree-motion-25b607c5')
trial=load(d)
labels=['春','夏','秋','冬','柳枝最大偏转采样','柳枝回位']
stats={k:[measure(a),measure(b)] for k,a,b in zip(labels,base,trial)}
print(json.dumps(stats,ensure_ascii=False))
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>树冠配色对比</title>
<style>body{max-width:880px;margin:4vh auto;padding:0 16px;background:#101719;color:#e6efee;font:16px/1.6 system-ui}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}div{overflow:hidden;border-radius:12px;aspect-ratio:1.25;background:black}img{width:100%;height:100%;object-fit:fill;transform:scale(4.2,2.953125) translate(-18.5%,-1%)}small{color:#a4b7bd}</style>
<h1>四季树与夜柳</h1><small>Unity 虚拟手势 · 左侧为 25b607c5 同源画面，右侧为配色候选。主相机局部放大，时间从触发起算。各自采样，峰值时刻可能略有不同。</small>"""
for k,a,b in zip(labels,base,trial):
 html+='<h3>'+k+'</h3><section>'
 for name,f in zip(['原版','候选'],[a,b]):
  html+=f'<figure><div><img alt="{name}{k}" src="data:image/png;base64,{f[2]}"></div><small>{name} · {f[0]:.2f} 秒</small></figure>'
 html+='</section>'
(d/'compare.html').write_text(html+'</html>',encoding='utf8')
(d/'metrics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
