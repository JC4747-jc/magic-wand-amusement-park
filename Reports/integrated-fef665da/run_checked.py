"""Entry point for bounded runs. Live validation also needs a dual-lock trace."""
import json
import sys
import prepare
from prepare import candidate_sha, digest, encode, here, match, preserve, project
from verify import check_replies, hash_file, read

proof_sha = "9d0d64aa9e40f1d6e0813cd4b12da4c0cc03478c5f1ee759b603e68959ba8a1a"
historical = {
    "discovery-release-7a16cfe7-r2": (
        "2900c34034fa8d38a13a023ce2413354ebc199832b88bdae83207068718102ec",
        "ebcda68b4f462d65debb8613414eedbc1b8d442bcefbd55a62160f49f77274a4"),
    "plant-long-7a16cfe7-r2": (
        "643d7c9715e3b2ade7a4946d64cf54ffcb58b9c31e3cbd6cfebdf26de97535f5",
        "309cd59e82c5352b2957f0b01513c5bba7ee535b072f145e353cab9b62095b51"),
}


def inputs():
    proof = json.loads(match((here/"input-proof.json").read_bytes(), proof_sha, "proof"))
    for name, sha in proof["generated"].items():
        match((here/name).read_bytes(), sha, name)
    return proof["pc"]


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
    assert 0 < int(first[1]) < 24 and choice > 55
    assert int(second[1]) == choice < int(recast[1]) == len(rows)
    waits = [e for e in events if e[0] == "Wait"]
    assert [int(w[1]) for w in waits] == list(range(24, choice+1)), "Incomplete mask interval"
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
            if 24 <= index <= 55:
                assert right["centerX"] < 390 and all(b["instance_id"] != old for b in boxes)
                masked += 1
            elif index < 24:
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
            assert index < 24 if event is cast1 else index > choice
        else:
            assert int(event[1]) == index
            if kind in ("Choose", "NewChoice"):
                assert rows[index-1]["weights_sha256"] == pc["yolov8n.pt"]
            if kind == "NewChoice":
                assert last_wait == choice
    assert masked and after_choice and index == len(rows)
    return dict(summary, firstID=old, releaseFrame=release, selectionFrame=choice,
                newID=new, maskedPlantReplies=masked, recastFrame=index)


def main():
    if sys.argv[1:] not in (["android", "--run"], ["live", "--run"]):
        raise SystemExit("Use android --run or live --run")
    pc = inputs()
    prepare.main()  # admission, process lock, scoped staging, restoration and original verifier
    if sys.argv[1] == "android":
        return
    run = here.name+"-live1"
    folder = here/run
    raw = project/".codex-tmp"/("park-plant-chain-checks-"+run)
    receipt = read(folder/"validated.json")
    assert receipt["candidate"] == candidate_sha
    trace, replies = [match((raw/n).read_bytes(), receipt["files"][n], n)
                      for n in ("trace.txt", "live-picf-replies.jsonl")]
    for old_trace, old_replies in historical.values():
        assert digest(trace) != old_trace and digest(replies) != old_replies, "Historical data"
    result = trace_check(trace.decode("utf-8-sig").splitlines(),
                         [json.loads(line) for line in replies.splitlines()], pc)
    result.update(candidate=candidate_sha, validator=hash_file(here/"run_checked.py"),
                  receipt=hash_file(folder/"validated.json"), scope=receipt["scope"])
    print("Dual-lock trace", preserve(folder/"dual-lock.json", encode(result)))


if __name__ == "__main__":
    main()
