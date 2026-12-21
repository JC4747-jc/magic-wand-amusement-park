"""Render the December A2 parameter sweep from local result tables."""
import csv
from pathlib import Path

here = Path(__file__).resolve().parent
def read(name):
    with (here/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

levels = sorted(read('sweep-scores.csv'), key=lambda r:-int(r['tau_pct']))
validation = read('holdout-scores.csv')
stages = read('stages-scores.csv')
checks = read('holdout-summary.csv')
assert len(levels)==13 and validation[1]['tau_pct']=='95' and validation[1]['passed']=='36'
assert all(float(r['gain_ms'])==0 for r in read('stages-summary.csv')
           if r['profile']=='noPreview' and r['scaled_stage'] in ('preview','return'))
def table(headers, rows):
    body = ''.join('<tr>'+''.join(f'<td>{val}</td>' for val in row)+'</tr>' for row in rows)
    head = ''.join(f'<th>{val}</th>' for val in headers.split())
    return f'<div><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def numbers(r):
    return [f"{float(r[k]):.2f}" for k in ('lag_ms','gain_ms','jitter_mm','step95_mm','ripple_mm_s','stop_mm')]+[r['passed']+'/36']

headers = '等效滞后/ms 减少/ms 抖动/mm 单帧P95/mm 速度波动/(mm/s) 急停误差/mm 通过数'
grid = table('时间常数 '+headers,[[r['tau_pct']+'%']+numbers(r) for r in levels])
names = {'baseline':'原版','normal':'仅普通显示','preview':'仅临时预览','return':'仅预览回切'}
stage_table = table('调至80%的阶段 '+headers,[[names[r['scaled_stage']]]+numbers(r) for r in stages])
profiles = dict(fresh12='11.98 Hz 主工况', fresh20='20 Hz', fresh29='28.9 Hz', sparse='6.2 Hz',
                gaps='三次断测',fps72='72 Hz 显示',noPreview='无临时预览',slow12='慢移 11.98 Hz',slow20='慢移 20 Hz')
cols = ('gain_ms','jitter_mm_pct','step95_mm_pct','ripple_mm_s_pct')
val_table = table('复核工况 滞后减少/ms 抖动增幅/% 单帧P95增幅/% 速度波动增幅/%',
    [[profiles[r['profile']]]+[f'{float(r[k]):.2f}' for k in cols] for r in checks
     if r['sigma_mm']=='all' and r['tau_pct']=='95'])
links = '　'.join(f'<a href="{name}">{title}</a>' for name,title in [
    ('sweep-summary.csv','分组结果'),('sweep-runs.csv','逐次回放'),('holdout-intervals.csv','配对区间'),
    ('holdout-summary.csv','独立复核'),('stages-summary.csv','分阶段结果'),('run.py','实验脚本')])
html = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>A2 显示平滑参数实验</title>
<style>
body{max-width:1020px;margin:3em auto;padding:0 4%;color:#183249;font:16px/1.75 "Microsoft YaHei",sans-serif}
header,small{color:#46647b}h1,h2{line-height:1.4}h1{font-size:1.8em}h2{margin-top:2em;font-size:1.24em}
strong,a{color:#08665e}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.9em;font-variant-numeric:tabular-nums}
td,th{white-space:nowrap;text-align:right;padding:.44em .6em;border-bottom:1px solid #dce4ea}
td:first-child,th:first-child{text-align:left}th{background:#e8eff6}section tbody tr:nth-child(6){background:#d7f5ea;font-weight:bold}
code{overflow-wrap:anywhere}@media print{body{font-size:10pt;margin:0}div{break-inside:avoid}h2{break-after:avoid}}
</style><header>MAGIC MR　/　2026-12-18　/　1.10.16　/　离线模拟</header>
<h1>A2 显示平滑实验　缩短时间常数能改善多少跟随滞后？</h1>
<p><strong>保留当前默认值。若要做头显对照，首选 95% 档。</strong>缩短 5% 在独立复核中平均减少 1.35 ms 等效滞后，约为 89 Hz 一帧时长的 12%。静止抖动增加 1.37%，速度波动增加 3.52%。改动幅度小，尚无实机证据证明用户能感受到改善。</p>
<h2>1　全程调整显示时间常数</h2>
<p>100% 沿用原算法，0% 直接显示目标位置。常规阶段的 37–23 ms 随速度变化，预览回切时最长使用 65 ms 时间常数。95% 对应 35.15–21.85 ms 和 61.75 ms。缩放的是时间常数，实际插值比例由每帧间隔决定。</p>
<p>下表各指标取主工况均值，输入约 11.98 Hz，显示约 89 Hz。最后一列覆盖所有工况。减少量为原版减去实验组，正值表示跟随更快。</p>
<section>'''+grid+'''</section>
<p>原计划的 100%、80%、60%、40%、20%、0% 中只有原版全部通过。80% 档可减少 5.35 ms，但主工况速度波动约增加 15.9%。加测后，94% 在慢移时的单帧位移和无预览低噪声时的速度波动超限。95% 是已测且全部通过的档位中，主工况滞后最低的一档。</p>
<h2>2　用另一批轨迹复核 95% 档</h2>
<p>独立种子下，主工况从 114.80 降至 113.45 ms。按种子配对重抽 2,000 次，平均减少量的 95% 区间为 1.343–1.353 ms，仅反映模拟随机性。九个工况的均值及各噪声档均通过筛选。</p>'''+val_table+'''
<h2>3　单独调整显示的三个阶段</h2>
<p>每次只将一个阶段调至 80%，其他阶段保持 100%。普通显示指没有临时预览且未处于回切缓冲的帧。预览回切指临时预览到期后向旧测量过渡的短暂阶段。</p>'''+stage_table+'''
<p>单改临时预览带来的主工况滞后改善最大，但速度波动超限。单改回切虽然全部通过，主工况反而多了 0.32 ms 滞后。无预览时，调整预览或回切均没有影响。三次单改各自保留不同的前帧位置，收益不能直接相加。</p>
<h2>4　方法与限制</h2>
<p>每个档位使用 9 个工况 × 64 个种子 × 3 档噪声，每条 16 秒。常规速度为 6、18、36 cm/s，慢移为 1 cm/s。噪声标准差取 0.6、1.5、3 mm，深度轴加倍。无预览组沿用主工况输入。主试验 22,464 次，独立复核 3,456 次，分阶段 6,912 次含重复基准。各组共享输入并独立推进显示历史。</p>
<p>沿用项目 1.10.14 的筛选标准。每种工况分别检查总体均值和三个噪声档，共 36 项分组检查，分组之间存在重叠。相对基准，抖动、速度波动、单帧位移 P95 增幅均不得超过 5%，运动、急停、反向及平均最大过冲误差增量均不得超过 0.5 mm，最大过冲 P95 增量不得超过 1 mm。逐条确认采用次数一致。筛选线用于回归检查，不代表人体感知阈值。</p>
<p>匀速段将显示位置与模拟真值的沿程差除以速度，按时间平均后在三档速度间等权汇总。抖动是静止段去均值后的三维均方根，速度波动为显示速度相对模拟真值的均方根误差。单帧位移 P95 先逐轨迹计算再平均。急停误差取停止后 180–230 ms。位置滤波、预测和预览输入均保持一致。100% 与 0% 已逐条复现上轮 A、C 组结果。</p>
<p>本轮运行 Unity 数学库和当前滤波代码，采用历史时序构造合成轨迹。未测头显真实帧率、绿框到模型的时间差或端到端延迟。下一步优先检查断测和低频定位，单纯调低显示平滑无法补回遗漏的测量。</p>
<p>在项目根目录执行 <code>python -B outputs/follow-a2-sweep-20261218/run.py</code>，再加 <code>--stages</code> 运行分阶段对照。依赖项目留存的 P0、P1、A1×A2 回放文件及本机 Unity。表格由同目录 report.py 读取 CSV 生成，正文记录此次结论。</p>
<p>'''+links+'''</p></html>'''
(here/'report.html').write_text(html,encoding='utf8')
