from run_checked import trace_check
from prepare import *
from verify import check_inputs,read,hash_file
n='5'
run=here.name+'-reconnect'+n
folder=here/run
log=reports/'bridge-plant-live-20261123'/run
raw=project/'.codex-tmp'/('park-plant-chain-checks-'+run)
proof=read(here/'input-proof.json')
plan=read(here/('reconnect'+n+'-input.json'))
check_inputs(plan,read(folder/'source-input.json'))
assert [x['path'] for x,y in zip(plan['payloadFiles'],read(here/'live-input.json')['payloadFiles']) if x!=y]==['Assets/Editor/CalibratedRoomMagicChainChecks.cs']
native=read(log/'resources.json')
svc=read(folder/'service-resources.json')
assert native['passed'] and not native['guardStop'] and native['exitCode']==0 and not svc['guardStops'] and svc['nativeExit']==0
assert native['sourceMetadataSha256'].lower()==hash_file(folder/'source-input.json') and svc['inputs']==proof['pc']
assert hash_file(folder/'frame.png')==photo_sha
lines=(raw/'trace.txt').read_text('utf-8-sig').splitlines()
rows=[json.loads(l) for l in (raw/'live-picf-replies.jsonl').read_bytes().splitlines()]
result=trace_check(lines,rows,proof['pc'])
delay,=[float(l.split()[-1]) for l in lines if l.startswith('Automatic reconnect after ')]
assert 1.99<=delay<8 and lines.count('Injected DisconnectSocket after first reply')==1
assert [x['weights_sha256'] for x in rows[:3]]==[proof['pc']['weights/best_yolo26n_assgn2_v6_50e.pt']]*2+[proof['pc']['yolov8n.pt']]
assert sum(l.startswith('StableButton ') for l in lines)==20
u=(log/'unity.log').read_text(errors='replace')
assert u.index('TEST_TRANSPORT_DROP_AFTER_FIRST_REPLY')<u.index('[Bridge] Connected',u.index('TEST_TRANSPORT_DROP_AFTER_FIRST_REPLY'))<u.index('TEST_TRANSPORT_AUTO_RECONNECTED')
assert '[Bridge] Read error' not in u
result.update(at=native['checkedAtUtc'],delay=delay,restored=restored(),scope='Editor local TCP reconnect before selection with real CPU inference, simulated input and hands',files={str(x):hash_file(x) for x in [log/'unity.log',log/'resources.json',folder/'service.log',folder/'service-resources.json',folder/'source-input.json',raw/'trace.txt',raw/'live-picf-replies.jsonl',here/('Reconnect'+n+'.cs.txt')]})
print(preserve(folder/'recovery.json',encode(result)),result['releaseFrame'],result['selectionFrame'],result['recastFrame'],delay)
