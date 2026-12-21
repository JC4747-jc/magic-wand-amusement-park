"""Plot the main factorial comparison and one prespecified direction reversal."""
import csv
import os
from pathlib import Path

here = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(here.parents[1]/'.codex-tmp'/'mpl-a1a2'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

def data(name):
    with (here/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

font = FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
bold = FontProperties(fname='C:/Windows/Fonts/msyhbd.ttc')
main = [r for r in data('summary.csv') if r['profile']=='fresh12' and r['sigma_mm']=='all']
trace = [r for r in data('example.csv') if 8.15 <= float(r['time_s']) <= 8.96]
colors = ['#205096','#088574','#C26124','#814792']
ink = '#142D42'
plt.rcParams.update({'text.color':ink,'xtick.color':ink,'ytick.color':ink,'font.size':11})
fig = plt.figure(figsize=(12,7.7), facecolor='white')
fig.text(.055,.928,'两层平滑对跟随延迟和稳定性的影响',fontproperties=bold,fontsize=21)
fig.text(.055,.875,'离线模拟    /    11.98 Hz 定位输入    /    89 Hz 显示    /    每组 192 条轨迹    /    三项指标均越低越好',fontproperties=font,fontsize=11)
labels = ['A   两层开启','B   关闭位置滤波','C   关闭显示平滑','D   两层关闭']
for i,(key,title) in enumerate([('lag_ms','等效滞后（ms）'),('jitter_mm','静止抖动（mm）'),('step95_mm','单帧位移 P95（mm）')]):
    ax = fig.add_axes([.205+i*.272,.573,.24,.225])
    values = [float(r[key]) for r in main]
    ax.barh(range(4),values,height=.54,color=colors)
    ax.set_xlim(0,max(values)*1.35)
    ax.set_ylim(3.55,-.55)
    for j,x in enumerate(values):
        ax.text(x+max(values)*.03,j,f'{x:.2f}',va='center',fontsize=11)
        if i==0:
            ax.text(-.62,j,labels[j],transform=ax.get_yaxis_transform(),fontproperties=font,va='center',fontsize=12)
    ax.set_title(title,loc='left',fontproperties=bold,fontsize=12)
    ax.set_axis_off()
fig.text(.055,.492,'快速反向时，关闭显示平滑的锚点更新呈阶梯状',fontproperties=bold,fontsize=14)
ax = fig.add_axes([.104,.157,.84,.282])
for group,field,color,label in [('A','truth_mm',ink,'模拟真值'),('A','display_mm',colors[0],'A  两层开启'),('C','display_mm',colors[2],'C  关闭显示平滑')]:
    part = [r for r in trace if r['group']==group]
    ax.plot([float(r['time_s']) for r in part],[float(r[field]) for r in part],
            color=color,label=label,linewidth=2.1,ls='--' if field=='truth_mm' else '-',
            drawstyle='default')
ax.set_xlim(8.15,8.96)
ax.set_ylabel('沿运动轴的位置（mm）',fontproperties=font)
ax.set_xlabel('模拟时间（秒）',fontproperties=font)
ax.grid(axis='y',color='#DFE7ED')
ax.spines[['top','right','left']].set_visible(False)
ax.legend(loc='upper right',prop=font,frameon=False)
fig.text(.055,.031,'曲线取主工况第一个种子、中等噪声，8.5 秒反向。等效滞后由沿运动方向的位置差换算，未测量头显端到端延迟。',fontproperties=font,fontsize=10)
fig.savefig(here/'comparison.png',dpi=145)
