"""Metadata selection for the locked six-profile archive. No model or pixel I/O."""
from collections import Counter
from pathlib import Path
import hashlib,json

OUT=Path('Reports/six-evaluation-scope-20261218')
PINS={
 'Reports/six-test-lock-20261218/test.json':'69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a',
 'Reports/review-sources-20261218/audit.json':'626b2065af1a34bd6d83d20c40a95500da3c730477f90375f84e43f3c3660c41',
 'Reports/review-sources-20261218/inventory.json':'e265cb4d8ee940d47ffda3c57f58f66d7b3eae5c58f8a6cf1e6f124e70f789c9',
 'Reports/six-test-lock-20261218/README.md':'0df67aa3e683abe00dbff2334bb2cb512d3fd9559abd623e3b36969bbc2e33b2'}
EXTRA={'bugs/commons-38693428':'679d1f3467c0d282748d26a8147ad6c3e3dbe03e310a476a75e95f88b0536598'}

def require(condition,message):
    if not condition:raise ValueError(message)

def load():
    docs=[]
    for name,pin in PINS.items():
        raw=Path(name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==pin,name)
        if name.endswith('.json'):docs.append(json.loads(raw))
    return docs

def key(r):
    return r['profile']+'/'+r['id']

def plan():
    lock,audit,inventory=load()
    require(inventory['audit_sha']==PINS['Reports/review-sources-20261218/audit.json'],'audit')
    require(audit['pins']['Reports/six-test-lock-20261218/test.json']==PINS['Reports/six-test-lock-20261218/test.json'],'lock')
    excluded=set(audit['exclude_from_blind'])
    blocked=set(inventory['excluded_sha256'])
    rows={key(r):r for r in lock['records']}
    require(len(rows)==len(lock['records'])==90 and excluded<=rows.keys(),'membership')
    require(all(rows[k]['image_sha256']==v for k,v in EXTRA.items()),'prior comparison')
    blocked.update(v for k in EXTRA for v in [rows[k]['image_sha256'],rows[k].get('source_sha256')] if v)
    reject={}
    pending=[]
    for k,r in rows.items():
        require(r['split']=='test' and r['profile'] in lock['names'],'unexpected split')
        if k in EXTRA:reject[k]='prior_similarity_inspection'
        elif k in excluded:reject[k]='prior_density_screen'
        elif blocked.intersection([r['image_sha256'],r.get('source_sha256')]):reject[k]='excluded_hash'
        else:pending.append(k)
    require(set(audit['exposed'])<=reject.keys() and len(reject)==27,'exposure')
    require(not lock['independently_reviewed'] and not inventory['approved_for_blind_evaluation'],'review state changed')
    def counts(keys):
        result={}
        for profile,names in sorted(lock['names'].items()):
            samples=[rows[k] for k in keys if rows[k]['profile']==profile]
            c=Counter(label for r in samples for label in r['classes'])
            result[profile]=dict(images=len(samples),backgrounds=sum(not r['classes'] for r in samples),
                                 boxes={n:c[n] for n in names})
        return result
    return dict(inputs=PINS,excluded=reject,excluded_hashes=sorted(blocked),
        excluded_counts=counts(reject),pending_metadata=sorted(pending),pending_counts=counts(pending),
        selected_for_inference=[],status='UNREVIEWED_NO_BLIND_EVALUATION')

def select(request):
    """Resolve candidate keys before any archive or model is opened. No fallback to all."""
    scope=plan()
    keys=list(request)
    require(keys and len(set(keys))==len(keys),'empty or repeated request')
    require(not set(keys).intersection(scope['excluded']),'excluded test record')
    require(set(keys)<=set(scope['pending_metadata']+scope['selected_for_inference']),'unknown test record')
    require(set(keys)<=set(scope['selected_for_inference']),'independent review missing')
    return [r for r in load()[0]['records'] if key(r) in keys]

def write_plan():
    scope=plan()
    path=OUT/'plan.json'
    path.parent.mkdir(exist_ok=True)
    raw=(json.dumps(scope,sort_keys=True,indent=2)+'\n').encode()
    if not path.exists():
        with path.open('xb') as f:f.write(raw)
    require(path.read_bytes()==raw,'plan drift')
    print(scope['status'],len(scope['excluded']),len(scope['pending_metadata']),len(scope['selected_for_inference']))

