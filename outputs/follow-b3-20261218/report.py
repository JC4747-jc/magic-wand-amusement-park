"""Render the B3 experiment, keeping real and synthetic denominators separate."""
import csv
from collections import Counter
from pathlib import Path

here=Path(__file__).resolve().parent
def read(name):
    with (here/name).open(encoding='utf8') as f:return list(csv.DictReader(f))
main,check=[{(r['scene'],r['mode']):r for r in read(prefix+'summary.csv')} for prefix in ('','verify-')]
names=dict(nine='九点基准',five='十字五点',three='纵向三点',one='单中心点',adaptive='五点 → 九点',rescue='九点 → 外侧六点',combo='五点 → 九点 → 外侧六点')
def table(head,rows):
    h=''.join(f'<th>{k}</th>' for k in head.split())
    b=''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)
    return f'<div><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def form(row,fields):
    return [f'{float(row[k]):.2f}' for k in fields.split()]
def summary(data):
    rows=[]
    for m,n in names.items():
        if ('positive',m) not in data:continue
        r=data['positive',m]
        assert int(r['n'])==3024 and int(r['valid'])==int(r['wrong'])+int(r['correct'])
        rows.append([n,*form(r,'valid_pct correct_pct'),r['wrong'],*form(r,'mae_mm good_hz'),f"{float(r['mean_us'])/1000:.3f}"])
    return table('方案 返回率/% 正确率/% 错深帧数 平均绝对误差/mm 正确更新/Hz 耗时/ms',rows)
def detail(data):
    rows=[]
    for m,n in names.items():
        if ('real',m) not in data:continue
        r=data['real',m]
        rows.append([n,r['valid'],r['preview_eligible'],*form(r,'attempts_mean mean_us p95_us')])
    return table('方案 返回深度/19 满足预览测深条件/19 平均点数 均值/μs P95/μs',rows)

actual=read('verify-inputs.csv')
event=read('verify-events.csv')
det=read('detections.csv')
samples=read('verify-events.csv.samples')
bad={int(r['index']) for r in event if r['mode']=='nine' and r['valid']=='0' and actual[int(r['index'])]['scene']=='real'}
counts=Counter(s['reason'] for s in samples if int(s['index']) in bad)
assert len(bad)==7 and counts=={'LOW_TEXTURE':20,'AMBIGUOUS_MATCH':15,'DISPARITY_AT_SEARCH_LIMIT':10,'OK':18}
assert len(det)==274 and sum(bool(r['score']) for r in det)==31
assert all(int(actual[i]['u'])<=105 for i in bad)
realrows=[]
for i in sorted(bad):
    c=actual[i]
    s=Counter(p['reason'] for p in samples if int(p['index'])==i)
    realrows.append([det[int(c['frame'])]['frame'],c['u'],s['LOW_TEXTURE'],s['AMBIGUOUS_MATCH'],s['DISPARITY_AT_SEARCH_LIMIT'],s['OK']])
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>B3 双目测深消融实验</title>
<style>
body{font:16px/1.76 "Microsoft YaHei",sans-serif;max-width:1050px;margin:3em auto;padding:0 4%;color:#173248}
header,small{color:#516779}h1,h2{line-height:1.4}h1{font-size:1.85em}h2{font-size:1.28em;margin-top:2em;border-top:1px solid #dee6eb;padding-top:1em}
strong,a{color:#00655d}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.91em;font-variant-numeric:tabular-nums}
th,td{padding:.48em;text-align:right;white-space:nowrap;border-bottom:1px solid #dce6eb}th{background:#eaf2f7}th:first-child,td:first-child{text-align:left}
tbody tr:first-child{background:#f1f9f6}code{overflow-wrap:anywhere} @media print{body{font-size:10pt;margin:0}div{break-inside:avoid}h2{break-after:avoid}}
</style><header>MAGIC MR　/　B3　/　2026-12-18　/　历史双目图像与模拟对照</header>
<h1>双目测深应在哪里省计算，在哪里增加采样？</h1>
<p><strong>保留九点作为兜底。先查目标在右眼里是否可见，再尝试弱纹理补采，最后优化单次计算耗时。</strong>直接减少点数虽快，遮挡时容易把前景当成目标。五点一致时提前返回、否则补到九点，在历史小样本中节省了约 8.5% 的平均测深时间。九点失败后向上下两端补采在模拟中有收益，历史样本尚未复现。</p>
<h2>1　历史 PICO 画面</h2>
<p>四批历史画面共 274 对。按原始行序上下翻转左右目，左目以 JPEG 90 重新编码并用项目 v9 检测器选取最高分框（640，置信度 0.28，IoU 0.7，最多 5 框）。31 对有候选，19 对满足当前跟随阶段 4 px 边界与至少 20×20 px 的尺寸要求，均来自同一段录像。检测框固定，未复现完整身份关联。其余图像不能直接计为漏检。没有真实距离标签，返回次数不表示测深正确次数。</p>'''
html+=detail(main)
html+='''<p>五点提前结束只发生在 2/19 帧。再次运行同一批历史帧，九点、五点转九点、组合策略平均耗时分别约 783、698、823 μs，均返回 12 次。每帧每方法轮换顺序计时 21 次取中位数，表中汇总各帧中位数。使用 PC 上的 Unity Mono，排除图像读取和检测，无法换算成头显 FPS。预览另要求至少 5 个内点且置信度不低于 0.04，三点和单点无法达到，实际预览还有位移等条件。</p>
<h2>2　为什么有框却没有深度？</h2>
<p>基准失败的 7 帧均来自画面左侧，框中心横坐标为 30–105 px。63 个采样点里，20 个纹理不足，15 个存在多个相近匹配，10 个落在视差搜索边界。剩余 18 个单点匹配没有在各自帧中形成足够一致的结果。</p>'''
html+=table('历史帧号 中心x/px 纹理不足 匹配歧义 搜索边界 单点匹配',realrows)
html+='''<p>原算法在右眼按 x−视差 搜索。以历史标定的约 407 px 焦距、63.9 mm 基线为例，距离 0.6 m 时预计视差约 43 px。若左眼中心 x=36 px，右眼对应点已经在画外。历史七帧没有距离真值，不能把每次失败都归为出界。</p>
<p>在复核组固定纹理和深度、只改变起始横坐标，九点的正确率从画面中部 97.22% 降至靠左起点 36 px 的 68.75%，起点 56 px 为 96.99%。靠左起点 36 px 时，九点有 67 帧错深，组合方案有 68 帧。应结合近期可信深度检查每个采样点的可用视差范围，不能只设统一的左边距。</p>
<h2>3　主实验与复核</h2>
<p>每批含 3,024 对有目标的中心区域合成图像。正确率为深度误差不超过 10 mm 的帧数除以全部输入帧数，拒绝返回不计正确。误差只在有返回的帧上计算。正确更新率为每秒通过跟随器且原始深度正确的次数，输入固定 30 Hz。三点只在三点都匹配且一致时返回，低误差伴随大量拒绝。</p>
<h3>第一批　12 个历史纹理，目标深度 0.40、0.60、0.96 m</h3>'''
html+=summary(main)
html+='<h3>复核批　同源录像另取 12 个纹理，更换宽度和距离</h3>'+summary(check)
html+='''<p>复核批组合方案相比九点多 215 帧正确深度，错深帧数同为 66。正确更新率增加 2.11 Hz。额外计算集中在困难帧，平均耗时略降，但单次 P95 {{timing}}。两批来自相同的两段历史左目录像，不属于独立设备验证。</p>
<h3>复核批按场景分解　正确率（%）</h3>'''
tests=[('clear','无遮挡'),('noise','噪声与亮度差'),('dim','低对比度'),('offset','框中心偏移'),('top','上方遮挡'),('center','中部遮挡'),('rightLoss','部分帧右目丢失'),('edge36','靠左 36 px'),('edge56','靠左 56 px'),('edge96','靠左 96 px')]
html+=table('场景 九点 五点 三点 单点 自适应 补采 组合',[[title]+[f"{float(check[s,m]['correct_pct']):.2f}" for m in names] for s,title in tests])
html+='''<p>单独的负例把原目标移除，继续给出过期框，框内只有具备清晰纹理的背景。每批 432 对，所有方案均能测出背景深度。直接把读数交给跟随器时，每个方案各采用了 396 次。此处故意跳过上游目标验证，说明仅凭多点一致性不能证明身份，不能当作项目实际误跟率。</p>
<h2>4　优化顺序</h2>
<p><strong>① 右目可见性与身份校验。</strong>在 StereoPatchMatcher.MatchPoint 记录可用视差上限，结合最近可靠位置和时间间隔识别明显不可能的匹配。对高置信框发生大幅深度突变时也记录并复核，避免错把背景或遮挡物当目标。已有弱候选、局部补测的位移检查应保留。快速接近与重新捕获需单独测试，防止门槛造成冻结。</p>
<p><strong>② 低纹理时有条件补采。</strong>在 StereoMeasurementCache.Measure 中保留九点，当纹理不足且外侧仍在目标内时，尝试在上下离中心约 35% 框高处各补三点。复核批低对比度正确率从 13.89% 增至 50.00%。目前是在所有九点失败时补采，按失败原因触发尚待实测。右目不可见或全空时应优先等待下一帧。</p>
<p><strong>③ 在测深时间确实影响性能时使用五点提前返回。</strong>五点全部有效、最低置信度 0.08 且视差极差不超过 1 px 才提前结束，否则复用已有结果补四角。第一批比九点少 2 个正确结果。应对照真机耗时、错误深度、连续定位间隔再决定是否启用。</p>
<h2>5　复现与边界</h2>
<p>模拟用 640×480 平行相机，焦距 320 px，基线 60 mm，目标宽度与视差取相同像素值。第一批 20、32、48 px，复核批 24、36、44 px。每组 12 帧，横移每帧 2 mm，背景视差 12 px，遮挡条视差 64 px。各序列从已知深度初始化，单独推进 TabletopVisualFollow。图像高度、遮挡、噪声均由脚本控制。额外左缘三组及无目标组不混入中心区域的正确率。没有模拟全部检测丢失、头部运动或业务逻辑。</p>
<p>基准调用原 EstimateDepth。实验分支共享生产 MatchPoint 和中位数实现，九点回退对照有效性、内点数、置信度及深度（容差 0.001 mm）。九、五、三点均至少需要 3 个一致内点，单点降为 1 个，仅用作极限对照。补采分支要求外侧六点独立提供至少 3 个内点，视差距中位数不超过 1.5 px，置信度中位数至少 0.10。组合分支按自适应、九点、补采顺序执行。模拟每帧各方法一次，轮转执行顺序，计时会受 PC 负载影响。</p>
<p>复现依赖项目的 B1 纹理缓存、原始历史画面、Unity Mono 及 Python 环境。用项目检测环境执行 detect.py 可重建检测表。按顺序运行 run.py、score.py，再分别带 --verify 参数运行两者，最后运行 report.py。正文对应本次数据。</p>'''
p95=[float(check['positive',m]['p95_us'])/1000 for m in ['nine','combo']]
html=html.replace('{{timing}}',f'由 {p95[0]:.2f} ms 变为 {p95[1]:.2f} ms')
for file,text in [('summary.csv','主实验'),('verify-summary.csv','复核'),('verify-events.csv.samples','历史逐点诊断'),('detections.csv','检测框'),('events.csv','逐帧'),('verify-events.csv','复核逐帧'),('Compare.cs','采样代码')]:
    assert (here/file).exists()
    html+=f'<a href="{file}">{text}</a>　'
(here/'report.html').write_text(html+'</html>',encoding='utf8')
