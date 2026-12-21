"""B3 metrics. Unknown real depth stays unlabelled; stale background is negative."""
import csv, statistics as st, math, sys
from pathlib import Path
from collections import defaultdict

here=Path(__file__).resolve().parent
def read(file):
    with (here/file).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def save(file,rows):
    with (here/file).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def p95(values):
    return sorted(values)[math.ceil(.95*len(values))-1] if values else ''
def avg(values):return round(st.fmean(values),6) if values else ''
verify='--verify' in sys.argv
prefix='verify-' if verify else ''
inputs=read(prefix+'inputs.csv')
records=read(prefix+'events.csv')
modes=['nine','five','three','one','adaptive','rescue']
if verify:modes.append('combo')
assert len(records)==len(inputs)*len(modes)
groups=defaultdict(list)
byindex=defaultdict(dict)
for r in records:
    i=int(r['index'])
    case=inputs[i]
    s=case['scene']
    mode=r['mode']
    assert mode not in byindex[i]
    byindex[i][mode]=r
    r.update(case)
    valid=int(r['valid'])
    assert int(r['applied'])<=valid
    r['pass5']=int(valid and int(r['accepted'])>=5 and float(r['confidence'])>=.04)
    if s not in ['real','background']:
        r['err']=1000*abs(float(r['depth'])-float(r['z'])) if valid else None
        r['correct']=int(valid and r['err']<=10)
        r['good_update']=int(r['correct'] and int(r['applied']))
        r['bad_update']=int(r['applied'])-r['good_update']
        r['big_error']=int(valid and r['err']>50)
        if not s.startswith('edge'):
            groups['positive',mode].append(r)
            groups['width'+r['width'],mode].append(r)
    groups[s,mode].append(r)
for i,g in byindex.items():
    assert set(g)==set(modes)
    if int(g['adaptive']['attempts'])==9 or int(g['rescue']['attempts'])==9:
        for m in ['adaptive','rescue']:
            if int(g[m]['attempts'])!=9:continue
            assert g[m]['valid']==g['nine']['valid']
            if g[m]['valid']=='1':assert abs(float(g[m]['depth'])-float(g['nine']['depth']))<=1e-6
    if g['nine']['valid']=='1':assert g['rescue']['attempts']=='9'
    if verify:
        ref=g['adaptive'] if g['adaptive']['valid']=='1' else g['rescue']
        assert all(g['combo'][k]==ref[k] for k in ('valid','depth','attempts'))
out=[]
for (s,m),rows in groups.items():
    val=[r for r in rows if int(r['valid'])]
    us=[float(r['us']) for r in rows]
    marked=s not in ['background','real']
    err=[r['err'] for r in val] if marked else []
    def total(key):return sum(int(r[key]) for r in rows)
    out.append(dict(scene=s,mode=m,n=len(rows),valid=len(val),valid_pct=round(100*len(val)/len(rows),3),
        preview_eligible=total('pass5'),attempts_mean=avg([int(r['attempts']) for r in rows]),
        mean_us=avg(us),median_us=st.median(us),p95_us=p95(us),
        correct=total('correct') if marked else '',wrong=len(val)-total('correct') if marked else '',
        correct_pct=round(100*total('correct')/len(rows),3) if marked else '',
        big_error=total('big_error') if marked else '',mae_mm=avg(err),p95_error_mm=p95(err),
        good_hz=round(30*total('good_update')/len(rows),3) if marked else '',
        wrong_updates=total('bad_update') if marked else '',applied=total('applied') if s!='real' else ''))
save(prefix+'summary.csv',out)
for r in out:
    if r['scene'] in ['positive','background','real']:
        print(*[r[k] for k in ('scene','mode','n','valid','preview_eligible','correct','wrong','big_error','mae_mm','good_hz','wrong_updates','mean_us','applied')])
for s in ['clear','noise','dim','offset','top','center','rightLoss','edge36','edge56','edge96']:
    print(s,[(r['mode'],r['correct_pct'],r['wrong']) for r in out if r['scene']==s])
print('real')
for i,g in byindex.items():
    if inputs[i]['scene']=='real':
        print(i,inputs[i]['u'],*[round(float(g[m]['depth']),3) if g[m]['valid']=='1' else '-' for m in modes])
print('adaptive fast:',[(s,sum(int(r['attempts'])==5 for r in groups[s,'adaptive'])) for s in ['real','positive']])
