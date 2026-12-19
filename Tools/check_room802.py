"""Replay scoring from the bounded room probe and verify both training runs."""
import json
from pathlib import Path
from hashlib import sha256
from room802_fit import sources
from launch_room802 import launcher
from score_six_boxes import score
from six802 import save, CLASSES

if not __debug__: raise RuntimeError('Assertions required')
ids=["six-win-compare-room802-20261219-r1","room-win-plus104-smoke-20261219-r1","room-win-base96-fit-20261219-r1","room-win-plus104-fit-20261219-r1"]
out=Path('Reports')/ids[0]
local=Path('.codex-tmp/yolo-training/artifacts')
def h(data): return sha256(data).hexdigest()
def read(p): return json.loads(p.read_bytes().decode('utf-8-sig'))
worker,guard=sources().values()
audit=dict(scope='development only',runs={},scores={})
options=None
for i,t in enumerate(ids):
    folder=Path('Reports')/t
    res=read(folder/'resources.json')
    raw=(local/t/'report.json').read_bytes()
    d=json.loads(raw)
    assert not res['guardStop'] and res['exitCode']==0 and not res['acceptedForDeployment']
    assert d['run_id']==res['runId']==t and not d['accepted_for_deployment']
    assert d['runner']==res['runnerSha256'].lower()==h(worker if i else Path('Tools/probe_room802.py').read_bytes())
    assert res['launcherSha256'].lower()==h(guard if i else launcher())
    audit['runs'][t]=h(raw)
    if not i:
        assert d['status']=='COMPARED_DEVELOPMENT_ONLY'
        models=d['models']
        save(out/'comparison.json',raw)
        continue
    assert d['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
    assert h((local/t/'best.pt').read_bytes())==d['best']
    n=[0,104,96,104][i]
    steps=n//4*(1 if i==1 else 20)
    assert d['stats']['optimizer_steps']==d['stats']['batches']==steps and d['stats']['parameter_changed']
    assert d['splits']['train']['images']==n and d['splits']['valid']['images']==25
    if i>1:
        assert models[t]['trainingReport']==h(raw) and models[t]['best']==d['best']
        if options: assert options==d['options']
        options=d['options']
    save(folder/'training.json',raw)
old=Path('Reports/six-win-compare-cut61-20261219-r1/comparison.json')
assert h(old.read_bytes())=='1586dda968951d00f94c84a729bfbf56d336f9b368fc97ccfd2bb5b3e47cad36'
prior=read(old)['models']['configured']['frames']
ref=models['configured']['frames']
train={x['image'] for x in read(Path('Reports/six802-20261219/manifest.json'))['records'] if x['side']=='train'}
assert not train.intersection(r['image'] for r in ref.values())
for tag,m in models.items():
    assert m['frames'].keys()==ref.keys()
    by={}
    for split,n in [('valid',25),('supplement',53)]:
        rows=[]
        for key,r in m['frames'].items():
            assert all(r[k]==ref[key][k] for k in ('split','image','truth'))
            if r['split']!=split:continue
            if tag=='configured' and split=='valid':
                assert prior[key]['standard']==r['detections'] and prior[key]['image']==r['image']
            assert score(CLASSES['room'],r['truth'],r['detections'])==r['counts']
            rows.append(r['counts'])
        assert len(rows)==n
        by[split]={c:{k:sum(row[c][k] for row in rows) for k in ('tp','fp','fn')} for c in m['totals']}
        print(tag,split,[sum(x[k] for x in by[split].values()) for k in ('tp','fp','fn')],by[split]['bed'])
    for c,v in m['totals'].items():
        assert all(sum(b[c][k] for b in by.values())==v[k] for k in v)
    audit['scores'][tag]=by
save(out/'audit.json',(json.dumps(audit,sort_keys=True,indent=2)+'\n').encode())
