"""Replay archived and diagnostic detections at fixed thresholds, no training."""
from pathlib import Path
import json,hashlib
from score_six_boxes import score,iou
from collections import Counter
if not __debug__:raise RuntimeError('Assertions required')
src=Path('Reports/six-win-compare-bugaudit-20261218-1')
changes=Path('Reports/small-bug-bounds-20261218')
dst=Path('Reports/six-win-compare-bugfloor-20261218-1')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,pin):
    assert digest(p)==pin,p
    return json.loads(p.read_bytes())
def save(p,b):
    if not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b
def decode(p,pin):
    assert digest(p)==pin
    c,x,y,w,h=map(float,p.read_text().split())
    return [[names[int(c)],list(map(round,[(x-w/2)*640,(y-h/2)*480,(x+w/2)*640,(y+h/2)*480]))]]
names=['Cockroach','Spider']
a=load(src/'comparison.json','ad8192b45ec9548989a374fb6700ad8fe253e7bf2e3dc2ec21bf1f862c33deaa')
meta=load(changes/'binding.json','38fe05248c93cdc1a03f7493381f51bf334d4f07c55c1690a77f1b31c3441736')
foot=load(src/'foot.json','8df690cd6225f8f7b60b49bf1ffed1876451f287406312256293f8a805a7ba5a')
raw=Path('.codex-tmp/yolo-training/artifacts')/dst.name/'report.json'
if not raw.exists():raw=dst/'comparison.json'
b=load(raw,'a7e3faf790bb24801d034387caa64c9c1cb24f58f1900f72b4c77f53fffc0c93')
guard=json.loads((dst/'resources.json').read_bytes())
assert guard['exitCode']==0 and guard['guardStop'] is None and guard['samples']
assert guard['runnerSha256']==b['runner']==digest(Path('Tools/local_bug_floor.py'))
assert guard['launcherSha256']==digest(Path('Tools/local_bug_floor.ps1'))
assert b['status']=='COMPARED_DEVELOPMENT_ONLY' and b['run_id']==dst.name
assert a['inputs']['score_six_boxes.py']==digest(Path('Tools/score_six_boxes.py'))
assert all(a[k]==b[k] for k in ['profile','weights','lineage','scope','inputs','prior'])
assert a['config']['conf']==.399 and b['config']==dict(a['config'],conf=.05)
assert len(a['rows'])==len(set(y['key'] for y in b['rows']))==199
edits={}
for m in meta['records']:
    key=m['key'].split('/')[1]
    alt=decode(changes/(key+'.candidate.txt'),m['annotation'])
    assert alt==m['candidate']
    edits[key]=(m['image'],m['old'],alt)
key=foot['key']
alt=decode(src/(key+'.proposed.txt'),foot['new_label'])
assert alt==[['Cockroach',foot['after']]]
edits[key]=(foot['image'],[['Cockroach',foot['before']]],alt)
def totals(truth,ds):
    return sum((Counter(v) for v in score(names,truth,ds).values()),Counter())
def clean(c):
    return [c[k] for k in ('tp','fp','fn')]
def dedup(ds):
    kept=[]
    for p in sorted(ds,key=lambda x:-x[1]):
        if all(q[0]!=p[0] or iou(p[2],q[2])<=.5 for q in kept):kept.append(p)
    return kept
summary={}
details=[]
for x,y in zip(a['rows'],b['rows'],strict=True):
    assert all(x[k]==y[k] for k in ['image','index','gt','key','small','split'])
    truth=x['gt']
    for row in [x,y]:
        assert sorted(dedup(row['raw']))==sorted(row['filtered'])
        assert score(names,truth,row['raw'])==row['counts'] and score(names,truth,row['filtered'])==row['after']
    assert [v for v in y['raw'] if v[1]>.399]==x['raw']
    alt=truth
    if x['key'] in edits:
        image,orig,alt=edits.pop(x['key'])
        assert x['split']=='train' and x['image']==image and len(truth)==1
        assert [[c,list(map(round,box))] for c,box in truth]==[[c,list(map(round,box))] for c,box in orig]
    if x['small'] or alt!=truth or x['split']!='train' and any(v['fn'] for v in x['after'].values()):
        details.append(dict(index=x['index'],key=x['key'],proposed=alt!=truth,raw=[
            [c,conf,iou(truth[0][1],box),iou(alt[0][1],box)] for c,conf,box in y['raw'] if c==truth[0][0] and len(truth)==1]))
    groups=[x['split']]
    if x['small']:groups.append('small')
    if not truth:groups.append('empty')
    for threshold in [.399,.35,.3,.25,.2,.15,.1,.05]:
        ds=[v for v in y['raw'] if v[1]>threshold]
        for group in groups:
            cur=summary.setdefault(str(threshold),{}).setdefault(group,dict(n=0,raw=Counter(),filtered=Counter(),candidate=Counter(),candidate_raw=Counter(),false_frames=0))
            cur['n']+=1
            cur['raw'].update(totals(truth,ds))
            cur['filtered'].update(totals(truth,dedup(ds)))
            cur['candidate'].update(totals(alt,dedup(ds)))
            cur['candidate_raw'].update(totals(alt,ds))
            cur['false_frames']+=int(bool(totals(truth,dedup(ds))['fp']))
assert not edits
for t,groups in summary.items():
    for v in groups.values():
        for k in ['raw','filtered','candidate','candidate_raw']:v[k]=clean(v[k])
    print(t,*[groups[g]['filtered'] for g in ['train','small','valid','empty','unassigned']],groups['small']['candidate'])
assert all(g['train']['raw']==g['train']['candidate_raw'] and
           g['train']['filtered']==g['train']['candidate'] for g in summary.values())
by_class={}
for cutoff in [.399,.35,.15,.05]:
    result={}
    for r in b['rows']:
        ds=dedup([v for v in r['raw'] if v[1]>(cutoff if v[0]=='Spider' else .399)])
        for group in [r['split']]+(['empty'] if not r['gt'] else []):
            counters=result.setdefault(group,{c:Counter() for c in names})
            for c,value in score(names,r['gt'],ds).items():counters[c].update(value)
    by_class[str(cutoff)]={k:{c:clean(v) for c,v in rows.items()} for k,rows in result.items()}
    print(cutoff,by_class[str(cutoff)]['train'],by_class[str(cutoff)]['valid'])
save(dst/'spider-only.json',json.dumps(dict(cockroach=.399,spider=by_class,approved=False),indent=2).encode())
save(dst/'comparison.json',raw.read_bytes())
save(dst/'score.json',json.dumps(dict(inputs={p.name:digest(p) for p in [src/'comparison.json',changes/'binding.json',src/'foot.json',dst/'resources.json']},diagnostic=digest(raw),approved=False,summary=summary,details=details),indent=2).encode())
