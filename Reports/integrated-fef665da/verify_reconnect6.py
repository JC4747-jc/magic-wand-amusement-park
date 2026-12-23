from verify import check_replies
def trace_check(lines, rows, pc):
    """Cross-check Shift.cs.txt events with the actual receiver replies, not just PASS."""
    summary = check_replies(rows, pc)
    events = [s.split() for s in lines if s.startswith(
        ("Pair ", "Choose ", "Wait ", "NewChoice ", "Accepted ", "Recast "))]
    actions = [e for e in events if e[0] not in ("Pair", "Wait")]
    assert [a[0] for a in actions] == ["Choose", "Accepted", "NewChoice", "Choose",
                                       "Accepted", "Recast"], "Incomplete reselection"
    first, cast1, restored, second, cast2, recast = actions
    for cast in (cast1, cast2):
        assert cast[1:6] == ["Appearance", "once", "using", "live", "frames"]
    old, new = first[2], second[2]
    assert old != new == restored[2] == recast[2]
    assert old in summary["plantIDs"] and new in summary["plantIDs"]
    choice = int(restored[1])
    assert 0 < int(first[1]) < 25 and choice > 56
    assert int(second[1]) == choice < int(recast[1]) == len(rows)
    waits = [e for e in events if e[0] == "Wait"]
    assert [int(w[1]) for w in waits] == list(range(25, choice+1)), "Incomplete mask interval"
    release = None
    for _, frame, discovery, controller, count in waits:
        assert count == "0" and discovery == controller, f"Lock mismatch at {frame}"
        if discovery == "-" and release is None:
            release = int(frame)
        assert discovery == (old if release is None else "-"), "Lock returned before selection"
    assert release and release < choice, "No prior release"

    index = 0
    last_wait = None
    masked = 0
    after_choice = 0
    for event in events:
        kind = event[0]
        if kind == "Pair":
            index += 1
            row = rows[index-1]
            assert int(event[1]) == row["frame_id"] == index and event[3] == "1"
            assert int(event[2]) == row["timestamp"], "Receiver and JSONL diverged"
            if row["weights_sha256"] != pc["yolov8n.pt"]:
                continue
            boxes = [b for b in row["detections"] if b["target_scene"] == "plant"]
            assert boxes
            right = max(boxes, key=lambda b: b["centerX"])
            if 25 <= index <= 56:
                assert right["centerX"] < 390 and all(b["instance_id"] != old for b in boxes)
                masked += 1
            elif index < 25:
                assert right["instance_id"] == old
            elif index >= choice:
                assert right["instance_id"] == new
                if index == choice:
                    assert right["centerX"] > 430
                else:
                    after_choice += 1
            else:
                assert right["centerX"] > 430 and right["instance_id"] != old
        elif kind == "Wait":
            assert int(event[1]) == index
            last_wait = index
        elif kind == "Accepted":
            assert index < 25 if event is cast1 else index > choice
        else:
            assert int(event[1]) == index
            if kind in ("Choose", "NewChoice"):
                assert rows[index-1]["weights_sha256"] == pc["yolov8n.pt"]
            if kind == "NewChoice":
                assert last_wait == choice
    assert masked==16 and after_choice and index == len(rows)
    return dict(summary, firstID=old, releaseFrame=release, selectionFrame=choice,
                newID=new, maskedPlantReplies=masked, recastFrame=index)



from prepare import *
from verify import check_inputs,read,hash_file
n='6'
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
assert u.split('TEST_TRANSPORT_DROP_AFTER_FIRST_REPLY')[1].count('[Bridge] Connected')==1
result.update(at=native['checkedAtUtc'],delay=delay,restored=restored(),scope='Editor local TCP reconnect before selection with real CPU inference, simulated input and hands',files={str(x):hash_file(x) for x in [log/'unity.log',log/'resources.json',folder/'service.log',folder/'service-resources.json',folder/'source-input.json',raw/'trace.txt',raw/'live-picf-replies.jsonl',here/('Reconnect'+n+'.cs.txt')]})
print(preserve(folder/'recovery.json',encode(result)),result['releaseFrame'],result['selectionFrame'],result['recastFrame'],delay)