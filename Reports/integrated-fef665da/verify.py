"""Reject historical receipts, incomplete plant traces and codegen-as-APK claims."""
import json
import sys
from pathlib import Path
from prepare import (base, candidate_sha, digest, here, match, photo_sha,
                     pins, preserve, project, reports, restored, encode)

if not __debug__:
    raise RuntimeError("Assertions required")


def read(path):
    return json.loads(path.read_bytes())


def hash_file(path):
    return digest(path.read_bytes())


def check_inputs(plan, receipt):
    assert plan["candidateSha256"] == candidate_sha and plan["sourceBase"] == base
    assert Path(receipt["candidateRoot"]).resolve() == project.resolve()
    expected = {v["path"]:v["sha256"].lower() for v in plan["payloadFiles"]}
    rows = receipt["payloadFiles"]
    actual = {v["path"]:v["sha256"].lower() for v in rows}
    assert len(rows) == len(actual) == len(expected) == len(plan["payloadFiles"])
    assert actual == expected, "Source receipt differs from the candidate"


def check_replies(rows, pc):
    expected = {pc["weights/best_yolo26n_assgn2_v6_50e.pt"],pc["yolov8n.pt"]}
    seen = set()
    plants = set()
    last = -1
    for row in rows:
        assert row["status"]=="OK" and row["scene"]=="discovery"
        assert row["width"]==640 and row["height"]==480 and row["frame_id"]>last
        last=row["frame_id"]
        assert row["weights_sha256"] in expected
        seen.add(row["weights_sha256"])
        for box in row["detections"]:
            if box["target_scene"]=="plant":
                assert row["weights_sha256"]==pc["yolov8n.pt"] and box["instance_id"]
                plants.add(box["instance_id"])
    assert seen==expected and len(plants)>=2
    return {"replies":len(rows), "plantIDs":sorted(plants)}


def verify(mode):
    live = mode=="live"
    assert mode in ("android","live")
    run = here.name+("-live1" if live else "-r4")
    folder = here/run
    proof = read(here/"input-proof.json")
    for path, value in pins.items():
        match(path.read_bytes(),value,path)
    for name, value in proof["generated"].items():
        match((here/name).read_bytes(),value,name)
    receipt = folder/"source-input.json"
    actual = read(receipt)
    check_inputs(read(here/(mode+"-input.json")),actual)
    fixture = reports/("bridge-live-plant-20261123-v2" if live else "room-passthrough-20261123-v2")/"editor-input.json"
    assert actual["replayBinding"].lower() == hash_file(fixture)
    evidence = {"base":base, "candidate":candidate_sha, "input":hash_file(receipt),
                "restored":restored(), "PICO":False, "apkAccepted":False}
    if live:
        log = reports/"bridge-plant-live-20261123"/run
        native = read(log/"resources.json")
        assert native["passed"] and not native["guardStop"] and native["exitCode"]==0
        assert native["sourceMetadataSha256"].lower()==hash_file(receipt)
        assert native["launcherSha256"].lower()==hash_file(here.parents[1]/"Tools/run_room_magic_review_bounded.ps1")
        svc = read(folder/"service-resources.json")
        assert svc["sourceBase"]==base and svc["candidateSha256"]==candidate_sha
        assert not svc["guardStops"] and svc["nativeExit"]==0 and svc["samples"]
        assert "replayScript" not in svc and svc["inputs"]==proof["pc"]
        assert svc["testLogSha256"]==hash_file(here/("tests-"+run+".txt"))
        assert svc["serviceLogSha256"]==hash_file(folder/"service.log")
        assert hash_file(folder/"frame.png")==photo_sha
        raw = project/".codex-tmp"/("park-plant-chain-checks-"+run)
        msg = (raw/"result.txt").read_text(encoding="utf-8-sig").strip()
        assert msg=="PASS: saved BridgeStereoFusion sent live Plant PICF, long mask released ID and explicit reselection recast A."
        for item in ["new-pot.png","main-plant-0.png","trace.txt"]:
            assert (raw/item).stat().st_size>0
        replies = [json.loads(x) for x in (raw/"live-picf-replies.jsonl").read_bytes().splitlines()]
        evidence.update(check_replies(replies,proof["pc"]))
        evidence.update(scope="Live CPU inference, public stereo fixture, simulated hands; no headset or art approval",
                        files={f.name:hash_file(f) for f in raw.iterdir() if f.is_file()},
                        service=hash_file(folder/"service-resources.json"),unity=hash_file(log/"unity.log"),
                        resources=hash_file(log/"resources.json"))
    else:
        result = read(folder/"build.log.resources.json")
        assert not result["guardStop"] and result["variant"]=="AllScenes"
        assert result["requestedBeeThreads"]==result["requestedIl2CppJobs"]==1
        assert result["preparationRequested"] and result["outcome"]=="CODEGEN_DAG_READY_NOT_APK"
        dag = (project/result["preparedDag"]).resolve()
        assert dag.is_relative_to(project/"Library/Bee") and dag.is_file()
        lines = (folder/"build.log").read_text(errors="replace").splitlines()
        marks = ["PARK_NATURAL_MODEL_CHECKS_PASS","PARK_SHARED_INTERACTION_REGRESSION_PASS",
                 "PROJECT_SCENE_AUDIT_PASS","STEREO_INTEGRATION_CHECKS_PASS",
                 "F2G_POSE_CHECKS_PASS","PASSTHROUGH_ROOM_PASS"]
        assert all(any(line.startswith(key) for line in lines) for key in marks)
        evidence.update(scope=result["outcome"], marks=marks, dag=hash_file(dag),
                        files={name:hash_file(folder/name) for name in
                               ("build.log","build.log.resources.json","build.ps1")})
    print(evidence["scope"],preserve(folder/"validated.json",encode(evidence)))


if __name__=="__main__":
    verify(sys.argv[1])
