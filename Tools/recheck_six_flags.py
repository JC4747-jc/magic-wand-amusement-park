"""Reproduce a sensitivity check on frozen development predictions only."""
import json
from pathlib import Path
from hashlib import sha256
from score_six_boxes import iou, score

base = Path('Reports/six-review-20261218')
def pinned(name, digest):
    data = (base/name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return json.loads(data)

queue = pinned('queue.json','596b901ccc0084388a6ce6f7f667d90d17ac9d6e53d4dae3aebc153f7b51a722')
visual = pinned('visual.json','54eaf6c90db3fa2093b53bce948d6ae5e7463c311c9b2a938bf657b3c30351c6')
# Alternative visible bounds on the 500px frames. No labels are rewritten.
cases = {
    'pet/commons-52117486': (None, None, '左犬右猫，原框保留。'),
    'room/commons-23228287': (2, [223,378,282,405], '金色远椅背在烛台右侧还有一小段可能可见，试算延伸至 x282。'),
    'room/commons-458854': (None, None, '墙边可见弧形椅背。右侧预测落在柜状家具上，暂不加框。原图限流，仅用本地版，需二审。'),
    'statue/commons-16506855': (0, [153,112,334,475], '旧批明确含权杖和球。试算按主体上举手截断，保留手掌，排除台座。')
}
assert set(cases) == {k for k,v in visual['notes'].items() if v['check']}
out = dict(queue=visual['queue'], independent_review=False, labels_changed=0, cases={})
totals = [[0,0,0],[0,0,0]]
valid = [r for r in queue['queue'] if r['split']=='valid']
assert len(valid)==96
for r in valid:
    key = r['key']
    gt, pred = r['gt'],r['pred']
    alt = gt.copy()
    detail = {}
    if key in cases:
        idx, box, note = cases[key]
        out['cases'][key] = detail = dict(note=note,label_sha256=r['label'],image_sha256=r['image'])
        if box:
            assert 0<=box[0]<box[2]<=r['size'][0] and 0<=box[1]<box[3]<=r['size'][1]
            alt[idx] = [gt[idx][0],box]
            detail.update(original=gt[idx],alternative=alt[idx],iou=iou(gt[idx][1],box))
    names = sorted({d[0] for d in gt+pred})
    for j,truth in enumerate((gt,alt)):
        counts = score(names,truth,pred)
        v = [sum(c[m] for c in counts.values()) for m in ('tp','fp','fn')]
        if not j:
            assert v[1:]==[r['fp'],r['fn']]
        totals[j] = [a+b for a,b in zip(totals[j],v)]
        if detail:
            detail[['baseline','sensitivity'][j]]=v
assert set(out['cases'])==set(cases)
out.update(valid=len(valid),order=['tp','fp','fn'],baseline=totals[0],sensitivity=totals[1])
print(json.dumps(out,ensure_ascii=False,indent=2))
