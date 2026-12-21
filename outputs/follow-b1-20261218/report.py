"""Generate the B1 report after running run.py."""
from pathlib import Path
import csv

root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

left=read('left-summary.csv')
stereo={(r['scene'],int(r['cap'])):r for r in read('stereo-summary.csv') if r['hz']=='all'}
caps=[0,5,8,12]
assert len(stereo)==48 and len(left)==8
assert all(int(r['windows'])==40 for r in stereo.values())
def table(headers,rows):
    head=''.join(f'<th>{k}</th>' for k in headers.split())
    body=''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)
    return '<div><table><thead><tr>'+head+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def leftrows():
    for c in caps:
        a,b=[r for r in left if int(r['cap'])==c]
        def total(k):return int(a[k])+int(b[k])
        yield [c,total('searches'),a['matches'],b['matches'],total('matches'),total('blue_matches'),
               a['proxy_gap95_ms']+' / '+b['proxy_gap95_ms'],a['proxy_max_gap_ms']+' / '+b['proxy_max_gap_ms']]
def fmt(record,*fields):
    return [f'{float(record[k]):.2f}' for k in fields]
def series(scene,field):
    return [fmt(stereo[scene,c],field)[0] for c in caps]

html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>B1 局部追踪补测实验</title>
<style>
body{color:#172e43;max-width:1010px;margin:3em auto;padding:0 4%;font:16px/1.75 "Microsoft YaHei",sans-serif}
header,small{color:#4b6378}strong,a{color:#00665a}h1,h2{line-height:1.4}h1{font-size:1.85em}h2{margin-top:2em;font-size:1.3em}
div{overflow:auto}td,th{border-bottom:1px solid #dce6e8;padding:.5em;text-align:right;white-space:nowrap}
table{width:100%;font-size:.92em;font-variant-numeric:tabular-nums;border-collapse:collapse}
th{background:#eaf2f7}td:first-child,th:first-child{text-align:left}tr:last-child td{background:#eef8f5}
code{overflow-wrap:anywhere}@media print{body{font-size:10pt;margin:0}div{break-inside:avoid}h2{break-after:avoid}}
</style>
<header>MAGIC MR　/　2026-12-18　/　B1　/　历史左目回放与受控双目模拟</header>
<h1>局部补测能填补多长的检测空档？</h1>
<p><strong>建议暂时保留自适应 12 次，并把后续排查重点放在连续测深失败和目标身份验证上。</strong>当目标持续可见却没有检测框时，第 9–12 次可以缩短空档。若第 7、8 次都没获得可用的三维位置，程序会在第 8 次停止。提高上限也无法解决这种停顿。</p>
<p>四组仅改变正式局部补测的次数上限。0 次仅接受检测测量。5 次组到达上限即停。8 次组要求前五次至少成功一次才允许第 6–8 次。现行 12 次组进一步要求第 7 或 8 次成功才开放第 9–10 次，第 9 或 10 次成功才开放第 11–12 次。计数按每个已验证的检测模板重新开始，400 ms 有效期不延长。</p>
<h2>1　历史画面中，8 次之后还有多少机会？</h2>
<p>使用两段 PICO 左目 JPEG，按召唤后区间取 1,654 和 1,266 帧。复用同帧 v9 检测结果，用当前 C# 追踪器重新搜索。表中间隔是符合颜色条件的参考框及找回框之间的发送时间差，单位为 ms，依次列出录像一和录像二。</p>'''
html+=table('上限 搜索数 第一段匹配 第二段匹配 总匹配 蓝色达标 间隔P95 最长间隔',leftrows())
html+='''<p>5 次增至 8 次，多搜 110 次，多匹配 68 帧。8 次增至 12 次，多搜 50 次，多匹配 41 帧（+7.3%），其中 32 帧来自第一段，9 帧来自第二段。后一次提高上限在两段中的 P95 都没有再下降，第二段最长间隔仍有 2.368 秒。搜索次数只能表示工作量，未测 CPU 耗时。</p>
<p>参考框沿用蓝色像素占比至少 18% 的近似条件，另要求宽至少 20 px、高至少 24 px，避开四周 4 px。相邻参考间仅对空回包或全部候选距参考中心超过 180 px 且不重叠的帧尝试补测。原始右目缺失，放宽为二维命中即可续次数，估算在固定参考与搜索机会下的乐观上限。颜色不验证身份，601 个匹配不能换算成 601 次正确三维更新。未复现完整选框和失锁状态。</p>
<h2>2　有真实位置参照的受控双目测试</h2>
<p>在模拟的连续 16 帧无检测框、目标始终可见且无遮挡的窗口中，检测恢复后再观察 3 帧。各窗口按 30 和 42 Hz 分别计算再等权平均。最长间隔均值是每个窗口内最长正确更新间隔的平均值，最坏值取所有窗口最大值。位置误差指缺框期间正式滤波位置到模拟真值的平均距离。</p>'''
html+=table('上限 正确补测/窗口 有效更新Hz 最长间隔均值/ms 最坏值/ms 位置误差/mm',
            [[c]+fmt(stereo['long',c],'local_good','good_hz','longest_ms','worst_gap_ms','held_error_mm') for c in caps])
html+='''<p>这些短窗口专门制造检测中断。有效更新率计入后续三帧中实际采用的正确检测，排除初始模板。低频率组遇到长间隔后还可能需要多次确认。数字仅适用于该压力条件。与长期运行的头显 Hz 不可直接比较。</p>
<h2>3　补测何时失效？</h2>
<p>每格为缺框期间平均正确补测次数。只有前两行分别缺 4 帧、8 帧，其余均缺 16 帧。</p>'''
cases=[('short','短缺框 4 帧'),('medium','中等缺框 8 帧'),('long','连续缺框 16 帧'),('partial','遮住目标顶部 18/80 行'),
       ('brief','第 4–6 帧完全遮挡'),('late','第 6–9 帧完全遮挡'),('noDepth','第 1–5 帧右目无图像内容'),('bad78','第 7、8 帧右目无图像内容')]
html+=table('情形 关闭 5次 8次 自适应12次',[[name]+series(scene,'local_good') for scene,name in cases])
html+='''<p>第 4–6 帧完全遮挡时，8 和 12 次组都在目标重现的第一帧恢复正确更新。关闭和 5 次组平均还需 342.86 ms。当遮挡改为第 6–9 帧，8 和 12 次组都还需 233.33 ms。这里以重现帧为时间零点，未计入传输、处理、显示延迟。第 7、8 帧右目失效时，12 次组也只搜 8 次。前 5 帧均无法测深时，所有开启组均只搜 5 次。</p>
<h2>4　同外观干扰物会让补测跟错吗？</h2>
<p>在指定帧移除原目标，放入相同纹理、相同深度、水平偏移 18 px 的替代物，持续至第 16 帧。这是刻意制造的身份混淆。表中为每个窗口平均被错误采用的局部三维更新次数。</p>'''
html+=table('替代时机 关闭 5次 8次 自适应12次',[[name]+series(scene,'local_bad') for scene,name in
              [('twin1','第 1 帧'),('twin6','第 6 帧'),('twin','第 9 帧'),('other','第 9 帧，换另一纹理')]])
html+='''<p>完全相同纹理从第一帧替换时，三种开启组都在 40/40 个窗口中误跟，12 次组的错误补测占 100%。第 9 帧替换时，12 次组平均已有 8 次正确补测，随后 4 次错误，错误占 33.3%。短预算组此时已停止搜索。换另一纹理的对照中未观察到错误采用。这些是极端条件下的结果，不能据此估算真实误跟概率。</p>
<h2>5　如何复核</h2>
<p>两段录像各取 6 个高置信、蓝色占比较高的框，缩放至 32×80 像素。编号 7、8 初始双目分别只有 2、1 个有效匹配点，无法建立位置，在四组共同排除。余下 10 个纹理 × 2 档输入频率 × 2 档匀速横移（45、135 px/s）× 12 种情形 × 4 个预算，共 1,920 个窗口。每种情形每组 40 个窗口，重复使用相同纹理。</p>
<p>采用 640×480 平行双目，固定视角、黑色背景、焦距 320 px、基线 60 mm、视差 32 px、目标深度 0.6 m。检测框和速度按已知轨迹输入，直接调用项目的 ShortVisualTrack、StereoMeasurementCache、StereoPatchMatcher 与 TabletopVisualFollow，使用与当前定位器一致的位移门槛。二维命中须通过测深、位移与跟随器确认才续次数。正确更新要求原目标在场、三维位置获采用且原始点误差不超过 10 mm。各组使用相同画面，独立维护状态。已检查次数上限、续次规则和共享阶段决策的一致性。</p>
<p>没有运行相机、实时 YOLO、完整身份关联、掉线重置或显示渲染。模拟允许窗口内继续等待检测返回，即使时长超过实机身份宽限。背景、光照和运动比实机简单。若要验证第 9–12 次在真机上的实际贡献，应优先统计 adaptiveSearch、adaptiveApplied 及遮挡后是否仍跟随原物体，并按模板年龄检查测深失败。</p>
<p>在项目根目录执行 <code>python -B outputs/follow-b1-20261218/run.py</code> 后执行同目录的 <code>report.py</code>。依赖原始左目录像、本地 v9 候选表、Python OpenCV/NumPy、Unity Mono 与项目既有编译工具。正文为本次记录，数据表由 CSV 生成。</p>'''
for file,name in [('left-summary.csv','左目汇总'),('left-events.csv','搜索明细'),('seed-checks.csv','初始测深'),('stereo-summary.csv','双目汇总'),('stereo-trials.csv','逐窗口'),('stereo-events.csv','逐帧'),('Stereo.cs','实验代码')]:
    assert (root/file).is_file()
    html+=f'<a href="{file}">{name}</a>　'
(root/'report.html').write_text(html+'</html>',encoding='utf8')
