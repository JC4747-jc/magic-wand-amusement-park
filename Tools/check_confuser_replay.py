"""Audit new unassigned bug candidates without modifying any split."""
from acquire_bug_confusers import prior,signature,pinned,aliases,dest,Path,json,digest,template,PAGE
from score_six_boxes import score,iou
from collections import Counter
if not __debug__:raise RuntimeError('Assertions required')
dst=Path('Reports/six-win-compare-confusers-20261219-1')
base=Path('Reports/bug-confusers-20261219')
def save(p,b):
    if not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b
src=Path('.codex-tmp/yolo-training/artifacts')/dst.name/'report.json'
if not src.exists():src=dst/'comparison.json'
raw=pinned(src,'c3ed6d640c8e067df5a4ae0b90d795dd862ae0ae25ce39309128c0b67868c1ad')
report=json.loads(raw)
guard=json.loads((dst/'resources.json').read_text(encoding='utf-8-sig'))
assert guard['exitCode']==0 and guard['guardStop'] is None and guard['samples']
assert guard['runnerSha256']==report['runner']==digest(Path('Tools/local_confusers.py'))
assert guard['launcherSha256']==digest(Path('Tools/local_confusers.ps1'))
assert guard['runId']==report['run_id']==dst.name and report['status']=='COMPARED_DEVELOPMENT_ONLY'
old=json.loads(pinned(Path('Reports/six-win-compare-bugfloor-20261218-1/comparison.json'),
    'a7e3faf790bb24801d034387caa64c9c1cb24f58f1900f72b4c77f53fffc0c93'))
assert all(old[k]==report[k] for k in ['profile','weights','inputs','prior','policy'])
assert old['config']==report['probe']==dict(report['config'],conf=.05) and report['config']['conf']==.399
records=json.loads(pinned(base/'binding.json',report['lineage']))['records']
assert digest(base/'labels.zip')==report['scope']
rows=[r for r in records if r['role']!='hold']
assert len(rows)==len(set(r['group'] for r in rows))==14
seen,known,_=prior()
names=['Cockroach','Spider']
summary={}
cases=[]
flags=[]
def dedup(ds):
    kept=[]
    for d in sorted(ds,key=lambda x:-x[1]):
        if all(d[0]!=q[0] or iou(d[2],q[2])<=.5 for q in kept):kept.append(d)
    return kept
for x,r in zip(report['rows'],rows,strict=True):
    assert x['key']==r['key'] and x['image']==r['frame'] and x['split']=='unassigned'
    assert [[c,list(map(round,b))] for c,b in x['gt']]==r['gt']
    tags=aliases([r['author'],r['group'],r['source_page']])
    assert not tags&seen
    seen.update(tags)
    sig=signature(pinned(dest/'frames'/(r['key']+'.jpg'),r['frame']))
    distances=[min((a^b).bit_count() for a in k for b in sig) for k in known]
    distance=min(distances)
    flags.extend((x['key'],i,d) for i,d in enumerate(distances) if d<=7)
    known.append(sig)
    assert sorted(x['raw'])==sorted(d for d in x['low'] if d[1]>.399)
    assert sorted(dedup(x['raw']))==sorted(x['filtered'])
    case=dict(key=x['key'],group=r['group'],taxon=r['taxon'],frameDistance=distance,index=x['index'])
    for mode,ds in [('default',x['raw']),('dedup',x['filtered']),('spider015',dedup([d for d in x['low']
            if d[1]>(.15 if d[0]=='Spider' else .399)])),('probe',dedup(x['low']))]:
        c=score(names,x['gt'],ds)
        if mode=='default':assert c==x['counts']
        if mode=='dedup':assert c==x['after']
        tot=summary.setdefault(mode,dict(allBoxes=Counter(),negativeFrames=0,negativeBoxes=0))
        for counts in c.values():tot['allBoxes'].update(counts)
        if not r['gt'] and ds:
            tot['negativeFrames']+=1
            tot['negativeBoxes']+=len(ds)
        case[mode]=c
    cases.append(case)
print(summary)
print('min distance',min(c['frameDistance'] for c in cases))
assert flags==[('inat-photo-753966747',271,6)],'unreviewed similarity change'
peer=template(PAGE)[1]['rows'][271]
assert peer['key']=='bugs/inat-photo-759434055' and peer['split']=='train'
assert peer['image']=='6d5c27fd441357d52642c2d45210f943ac8c1171c821470f012bc98bd551e6a8'
cases[8]['similarityReview']=dict(peer=peer['key'],peerImage=peer['image'],
    finding='house centipede on rough plaster versus spider on smooth panel with seam',
    holdForGrouping=True)
save(dst/'comparison.json',raw)
save(dst/'score.json',json.dumps(dict(summary=summary,cases=cases,approved=False),indent=2).encode())
print(digest(dst/'score.json'))
