"""Non-mutating regression tests: examples are not run receipts."""
import copy
import json
from pathlib import Path
import unittest

from prepare import (android, candidate_sha, digest, here, match, plant,
                     project, service, source)
from verify import check_inputs, check_replies, read


class ReceiptGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read(here/"android-input.json")
        cls.live = read(here/"live-input.json")
        cls.candidate = read(source/"candidate.json")
        cls.proof = read(here/"input-proof.json")

    def receipt(self, plan):
        return dict(candidateRoot=str(project), payloadFiles=copy.deepcopy(plan["payloadFiles"]))

    def test_correct_candidate_and_fixture_scope(self):
        self.assertEqual(digest((source/"candidate.json").read_bytes()), candidate_sha)
        for plan, size in [(self.plan,1860), (self.live,1866)]:
            self.assertEqual(len(plan["payloadFiles"]), size)
            check_inputs(plan, self.receipt(plan))
        self.assertEqual(self.live["payloadFiles"][:1860], self.plan["payloadFiles"])
        self.assertEqual(self.live["payloadFiles"][1860]["path"],"Assets/Editor/CalibratedParkReplayChecks.cs")

    def test_frozen_parent_is_not_this_candidate(self):
        prior = read(android/"candidate-input.json")
        with self.assertRaises(AssertionError):
            check_inputs(self.plan,self.receipt(prior))

    def test_single_stale_script_rejected(self):
        for path, change in self.candidate["changes"].items():
            if not path.startswith("Assets/"):
                continue
            with self.subTest(path=path):
                rows = self.receipt(self.live)
                next(x for x in rows["payloadFiles"] if x["path"]==path)["sha256"]=change["before"]
                with self.assertRaises(AssertionError):
                    check_inputs(self.live,rows)

    def test_no_ordinary_fixture_substitution(self):
        key="Assets/Editor/CalibratedRoomMagicChainChecks.cs"
        receipt=self.receipt(self.live)
        item=next(v for v in receipt["payloadFiles"] if v["path"]==key)
        self.assertEqual(item["sha256"],digest((plant/"Shift.cs.txt").read_bytes()))
        item["sha256"]=self.candidate["editorOnlyExtras"][key]
        with self.assertRaises(AssertionError):
            check_inputs(self.live,receipt)

    def test_mixed_scopes_and_duplicate_input(self):
        with self.assertRaises(AssertionError):
            check_inputs(self.live,self.receipt(self.plan))
        receipt=self.receipt(self.live)
        receipt["payloadFiles"][-1]=receipt["payloadFiles"][0]
        with self.assertRaises(AssertionError):
            check_inputs(self.live,receipt)

    def test_wrong_checkout_rejected(self):
        receipt=self.receipt(self.plan)
        receipt["candidateRoot"]=self.candidate["folder"]
        with self.assertRaises(AssertionError):
            check_inputs(self.plan,receipt)

    def test_router_before_patch_rejected(self):
        for name in ("scene_router.py","test_scene_router.py"):
            data=(service/name).read_bytes()
            change=self.candidate["changes"]["object-detection-demo/"+name]
            self.assertEqual(self.proof["pc"][name],change["after"])
            match(data,change["after"],name)
            with self.assertRaises(ValueError):
                match(data,change["before"],name)

    def test_reply_integrity_controls(self):
        # Simulated protocol controls only, no detection or gesture claim.
        pc=self.proof["pc"]
        plant_hash=pc["yolov8n.pt"]
        fire_hash=pc["weights/best_yolo26n_assgn2_v6_50e.pt"]
        def frame(number,weights,ids):
            return dict(frame_id=number,width=640,height=480,scene="discovery",status="OK",
                        weights_sha256=weights,detections=[dict(target_scene="plant",instance_id=i) for i in ids])
        rows=[frame(1,fire_hash,[]),frame(2,plant_hash,["a","b"])]
        self.assertEqual(check_replies(rows,pc)["replies"],2)
        for invalid in (rows[:1],rows[1:],rows+rows,[rows[0],frame(2,plant_hash,["a"])],
                        [rows[0],frame(2,"different",["a","b"])],
                        [frame(1,fire_hash,["a"]),rows[1]], [rows[0],dict(rows[1],status="Error")]):
            with self.assertRaises(AssertionError):
                check_replies(invalid,pc)




class TraceGates(unittest.TestCase):
    """Historical captures are controls only. Matching PASS is not new acceptance."""

    @classmethod
    def setUpClass(cls):
        import run_checked
        cls.checker = run_checked
        cls.pc = run_checked.inputs()
        cls.base = Path("D:/MagicMRSourceCandidate/20261120/.codex-tmp")

    def load(self, name):
        folder = self.base/("park-plant-chain-checks-"+name)
        for file, sha in zip(("trace.txt", "live-picf-replies.jsonl"), self.checker.historical[name]):
            self.checker.match((folder/file).read_bytes(), sha, name+file)
        lines = (folder/"trace.txt").read_text(encoding="utf-8-sig").splitlines()
        rows = [json.loads(line) for line in (folder/"live-picf-replies.jsonl").read_bytes().splitlines()]
        return lines, rows

    def test_released_locks_are_accepted_as_control_only(self):
        result = self.checker.trace_check(*self.load("discovery-release-7a16cfe7-r2"), self.pc)
        self.assertEqual(result["releaseFrame"], 36)
        self.assertEqual(result["selectionFrame"], 62)
        self.assertEqual(result["newID"], "7d17e205ef4f:left:4")

    def test_discovery_release_with_stale_controller_lock_rejected(self):
        with self.assertRaises(AssertionError):
            self.checker.trace_check(*self.load("plant-long-7a16cfe7-r2"), self.pc)

    def test_short_mask_pass_is_not_long_mask_acceptance(self):
        folder = self.base/"park-plant-chain-checks-discovery-short-7a16cfe7-r2"
        lines = (folder/"trace.txt").read_text(encoding="utf-8-sig").splitlines()
        rows = [json.loads(line) for line in (folder/"live-picf-replies.jsonl").read_bytes().splitlines()]
        with self.assertRaises(AssertionError):
            self.checker.trace_check(lines, rows, self.pc)


if __name__=="__main__":
    unittest.main()
