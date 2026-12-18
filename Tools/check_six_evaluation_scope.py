"""Check the real CLI without allowing any ZIP or image access."""
from pathlib import Path
import hashlib,json,runpy,sys
from unittest.mock import patch
import six_evaluation_scope as policy

def guard(event,args):
    if event=='open' and str(args[0]).casefold().endswith(('.zip','.jpg','.png','.jpeg','.pt','.onnx','.webp')):
        raise RuntimeError('unexpected media or model access')
sys.addaudithook(guard)
runner='Tools/lock_six_test_20261218.py'
with patch.object(sys,'argv',[runner,'--evaluation-plan']):
    try:runpy.run_path(runner,run_name='__main__')
    except SystemExit as e:policy.require(e.code==0,'CLI failure')
    else:raise RuntimeError('expected CLI exit')
path=policy.OUT/'plan.json'
scope=json.loads(path.read_bytes())
policy.require(scope==policy.plan(),'report mismatch')
lock,_,inv=policy.load()
excluded=set(scope['excluded'])
pending=set(scope['pending_metadata'])
policy.require(len(excluded)==27 and len(pending)==63 and not pending&excluded,'coverage')
policy.require(excluded|pending=={policy.key(x) for x in lock['records']},'membership')
policy.require(not scope['selected_for_inference'],'premature selection')
for r in lock['records']:
    blocked=bool({r.get('source_sha256'),r['image_sha256']}&set(scope['excluded_hashes']))
    policy.require(blocked==(policy.key(r) in excluded),'hash membership')
    profile=r['profile']
    for cls in lock['names'][profile]:
        n=sum(x['classes'].count(cls) for x in lock['records'] if x['profile']==profile)
        policy.require(n==sum(scope[k][profile]['boxes'][cls] for k in ['excluded_counts','pending_counts']),cls)
def reject(keys,reason):
    try:policy.select(keys)
    except ValueError as e:policy.require(reason in str(e),str(e))
    else:raise RuntimeError('admitted invalid selection')
for k in sorted(excluded):reject([k],'excluded')
for k in sorted(pending):reject([k],'review missing')
reject(list(excluded|pending),'excluded')
reject(sorted(pending),'review missing')
reject(['room/unknown'],'unknown')
reject([],'empty')
reject([min(pending)]*2,'repeated')
for k in policy.PINS:
    with patch.dict(policy.PINS,{k:'invalid'}):reject([min(pending)],k)
report=dict(inputs=policy.PINS,cli=runner,plan_sha=hashlib.sha256(path.read_bytes()).hexdigest(),
    invalid_pin_tests=4,excluded_denied=len(excluded),pending_denied=len(pending),batch_and_format_denied=5,
    model_inference=False,independent_review=False)
raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
p=policy.OUT/'checks.json'
if not p.exists():
    with p.open('xb') as f:f.write(raw)
policy.require(p.read_bytes()==raw,'check drift')
print(report['plan_sha'],scope['excluded_counts'])

