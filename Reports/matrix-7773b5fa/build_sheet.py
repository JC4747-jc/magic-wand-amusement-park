from pathlib import Path as P
import json,hashlib,base64,re,csv
d=P(__file__).resolve().parent
old=d.parent/'bridge-matrix-20261222'
fit=d.parent/'statue-fit-20261222'
read=lambda p:json.loads(p.read_bytes())
e=read(d/'evidence.json')
page=(old/'PICO-ab264215.html').read_text('utf8')
page=page.replace("选 Pet。","选 Pet。虚拟猫狗最长边已调到 48 厘米，本版保留梦境气泡高度调整。请转头观察气泡是否挡住耳朵，再横挥戳破。")
prev=read(old/'evidence.json')
for key in ['source','apk']:
 page=page.replace(prev[key],e[key]).replace(prev[key][:8],e[key][:8])
page=page.replace('先试出租屋和宠物即可。','时间有限可先试<a href="#s3">出租屋</a>和<a href="#s5">漫画萌宠</a>，其余保留“未测”即可导出。无需连接电脑运行 YOLO。')
page=page.replace('id=s2>历史石像</h2>', '''id=s2>历史石像</h2>
<p>选择 Statue → Virtual test。先在下方 D 项检查人形，再试铜兽。想单独记录两种造型的校准效果，请展开 D 项的对照图。侧移一步，观察树干和角色是否重叠。</p>''')
page=page.replace('选 Room。测试 C 时观察水母悬停，再点 Stop，确认水母淡出后能再次召唤。D 需要确认天花板。','选 Room，保留 Magic window。先张掌横挥召唤水母，再点 Plane，食指移到施法点上方约 35 厘米并捏合确认虚拟天花板。松开，手回到施法点，握拳再张开触发 D。点 Stop 后再试横挥，检查水母能否重新召唤。')
page=page.replace('id=s0>四季树</h2>','id=s0>四季树</h2><p>Tree → Virtual test → Four seasons。先试自然风横挥，再捏合切换动漫风重试，在备注中区分两种风格。</p>').replace('在 Tree 内选择打人柳预览。','Tree → Virtual test → Whomping willow。手先离开菜单，再捏合切换暗色。')
page=page.replace('未测项请留空。','请用备注记录异常发生的录屏时间。').replace('记录只保留在当前页面','未导出的记录只保留在当前页面')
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
 if k=='Statue-C':part=part.replace(x['note'],'STATUENOTE').replace('原创故事','藏品与寓言').replace('STATUENOTE',x['note'])
 tips={
 'Statue-C':'张掌横挥，观察四页自动翻页。前两页介绍博物馆藏品，后两页是虚构故事。检查页脚编号是否清楚。本版无石像配音。',
 'Room-A':'快速捏合松开看水彩。画圈展开湖景后，保持手部追踪，再捏合切换赛博、切回水彩。观察湖面是否消失和四行手势提示是否完整。',
 'Tree-A':'捏合松开，比较自然风和动漫风下的春季粉色树冠。',
 'Tree-B':'画圈后观察树干上的小脸和表情。',
 'Tree-C':'横挥四次，每次等约 3 秒。请录下春粉、嫩绿、夏绿、秋橙、冬季疏枝和回春。此帧是第一次横挥后的过渡。',
 'Tree-D':'握拳再张开，看夏季落叶的方向和持续时间。',
 'Willow-A':'捏合松开后切换暗色。展开下方对照图，观察青色柳枝在真实背景下是否清晰。',
 'Willow-B':'暗色风格。画圈后观察抽打及约 3 秒内回位。',
 'Willow-C':'观察树干标记的明暗起伏。',
 'Willow-D':'检查封印和宝箱，点 Stop 看是否清除。'}
 if k in tips:
  part=part.replace(x['note'],tips[k]);x['note']=tips[k]
 if k=='Willow-A':
  part+='<details><summary>查看捏合前后 · 三帧对照</summary><p>Unity 虚拟目标，仅供比较。百分比为暗色补光参数。</p>'
  for frame in e['selected']:
   data=(d/frame['file']).read_bytes()
   assert hashlib.sha256(data).hexdigest()==frame['sha256']
   title='施法前' if frame['seconds']<0 else '触发后 %.2f 秒'%frame['seconds']
   part+=f'''<p>{title} · 补光 {frame["fill"]:.0%}</p><img loading="lazy" alt="{title}" src="data:image/png;base64,{base64.b64encode(data).decode()}" onclick="zoom(this)">'''
  part+='</details>'
 if k=='Room-D':
  tip='糖果从左右两侧落下。观察至少 4 秒，缓慢转头再回正，检查视野边缘、菜单和水母。点 Stop 后检查是否清空。'
  part=part.replace(x['note'],tip)
  x['note']=tip
  panel='<details><summary>历史参考 · 下落、停止和四效同屏</summary>'
  for folder,fn,title in [('rain-offset-7377ddd5','rain1.png','虚拟目标 · 下落中'),('rain-offset-7377ddd5','stopped.png','虚拟目标 · Stop 后'),('rain-stereo-7377ddd5','recognized-room-effects.png','实拍照片重复输入与模拟手势 · 四效同屏，非头显画面')]:
   raw=(d.parent/folder/fn).read_bytes()
   hashes=read(d.parent/'rain-offset-7377ddd5'/'publication-receipt.json')['files']
   assert hashlib.sha256(raw).hexdigest()==hashes[f'Reports/{folder}/{fn}']
   panel+=f'<p>{title}</p><img loading="lazy" alt="{title}" src="data:image/png;base64,{base64.b64encode(raw).decode()}" onclick="zoom(this)">'
  part+=panel+'</details>'
 if k=='Statue-D':
  tip='六朵荷花在画面内，树刚开始生长。请看到完全展开，检查树干遮挡、铜兽亮度和校准后的落点。'
  part=part.replace(x['note'],tip)
  x['note']=tip
  part+='<details><summary>花园展开对照 · 4 项补测</summary><p>每项从全新虚拟目标开始。以下为历史石像校准参考图，记录单列，不计入 28 项。</p>'+''.join(extra)+'</details>'
 x.update(sha256=r[8],seconds=float(r[6]))
 page=page[:start]+part+page[stop:]
page=page.replace("const rows=", "const gardens=Array.from(document.querySelectorAll('[data-check]'));\nconst rows=").replace('function results(){return rows.map','function results(items=rows){return items.map').replace('observations:results()', 'observations:results(),gardenChecks:results(gardens)').replace("+' / 28'", "+' / 28　花园 '+results(gardens).filter(x=>x.result!=='未测').length+' / 4'").replace('已记录 0 / 28','已记录 0 / 28　花园 0 / 4')
(d/'review.json').write_bytes(json.dumps(notes,ensure_ascii=False,indent=2).encode())
(d/'PICO-7773b5fa.html').write_bytes(page.encode())
