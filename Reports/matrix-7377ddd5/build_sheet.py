from pathlib import Path as P
import json,hashlib,base64,re,csv
d=P(__file__).resolve().parent
old=d.parent/'bridge-matrix-20261222'
fit=d.parent/'statue-fit-20261222'
read=lambda p:json.loads(p.read_bytes())
e=read(d/'evidence.json')
page=(old/'PICO-ab264215.html').read_text('utf8')
prev=read(old/'evidence.json')
for key in ['source','apk']:
 page=page.replace(prev[key],e[key]).replace(prev[key][:8],e[key][:8])
page=page.replace('先试出租屋和宠物即可。','先测<a href="#s2">石像花园</a>，有空再测出租屋和宠物。')
page=page.replace('id=s2>历史石像</h2>', '''id=s2>历史石像</h2>
<p>选择 Statue → Virtual test。先在下方 D 项检查人形，再试铜兽。想单独记录两种造型的校准效果，请展开 D 项的对照图。侧移一步，观察树干和角色是否重叠。</p>''')
rows=list(csv.reader((d/'matrix.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
notes=read(old/'review.json')
extra=[]
for species,label in [('Statue','Marble statue · 人形'),('BronzeBeast','Bronze beast · 铜兽')]:
 for mode,tip in [('preview','未校准，直接握拳张开'),('fit','先用 Fit 确认底部和顶部，再用 Plane 确认平面，握拳张开')]:
  fn=f'{species}-{mode}-Statue-D-open.png'
  raw=(fit/fn).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==next(iter(read(fit/'evidence.json').values()))['hashes'][fn]
  k=species+'-'+mode
  extra.append(f'''<div data-check="{k}"><p>{label}　{tip}</p><img loading="lazy" alt="{label} {mode}" src="data:image/png;base64,{base64.b64encode(raw).decode()}" onclick="zoom(this)"><select aria-label="{k}"><option>未测</option><option>符合预期</option><option>未触发</option><option>位置偏移</option><option>遮挡或出框</option><option>看不清</option></select><input aria-label="{k} 备注" placeholder="备注 / 录屏时间"></div>''')
for r,x in zip(rows,notes):
 k=r[7][:-4]
 assert x['id']==k
 start=page.index('<article data-id="'+k+'"')
 stop=page.index('</article>',start)
 part=page[start:stop]
 raw=(d/r[7]).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==r[8]
 part=re.sub('data:image/png;base64,[^"]+','data:image/png;base64,'+base64.b64encode(raw).decode(),part)
 part=re.sub('触发后 [0-9.]+ 秒','触发后 '+r[6]+' 秒',part)
 if k=='Statue-D':
  tip='六朵荷花在画面内，树刚开始生长。请看到完全展开，检查树干遮挡、铜兽亮度和校准后的落点。'
  part=part.replace(x['note'],tip)
  x['note']=tip
  part+='<details><summary>花园展开对照 · 4 项补测</summary><p>每项从全新虚拟目标开始。以下是同一版脚本的编辑器展开图，记录单列，不计入 28 项。</p>'+''.join(extra)+'</details>'
 x.update(sha256=r[8],seconds=float(r[6]))
 page=page[:start]+part+page[stop:]
page=page.replace("const rows=", "const gardens=Array.from(document.querySelectorAll('[data-check]'));\nconst rows=").replace('function results(){return rows.map','function results(items=rows){return items.map').replace('observations:results()', 'observations:results(),gardenChecks:results(gardens)').replace("+' / 28'", "+' / 28　花园 '+results(gardens).filter(x=>x.result!=='未测').length+' / 4'").replace('已记录 0 / 28','已记录 0 / 28　花园 0 / 4')
(d/'review.json').write_bytes(json.dumps(notes,ensure_ascii=False,indent=2).encode())
(d/'PICO-7377ddd5.html').write_bytes(page.encode())
