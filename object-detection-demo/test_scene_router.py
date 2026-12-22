"""Protocol/resource-policy tests with explicit predictors; not recognition accuracy."""
from dataclasses import dataclass
import io
import json
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scene_protocol import read_packet
from scene_router import SceneRouter, reject_ambiguous_bugs, suppress_merged_plant


class PlantPairTests(unittest.TestCase):
    def setUp(self):
        def pot(x1, x2, score):
            return {'class': 'PottedPlant', 'confidence': score,
                    'x1': x1, 'x2': x2, 'y1': 0, 'y2': 100}
        self.a, self.b, self.union = pot(0, 54, .72), pot(46, 100, .61), pot(0, 100, .45)

    def test_union_order_and_other_labels(self):
        from itertools import permutations
        other = {'class': 'chair'}
        for order in permutations([self.a, self.b, self.union, other]):
            self.assertEqual(suppress_merged_plant(list(order)),
                             [x for x in order if x is not self.union])

    def test_keep_uncertain_and_separate_plants(self):
        for delta in [dict(confidence=.60), dict(x1=25, x2=75), dict(x1=100, x2=140),
                      dict(y2=135), {'class': 'chair'}]:
            boxes = [self.a, self.b, dict(self.union, **delta)]
            self.assertEqual(suppress_merged_plant(boxes), boxes)
        for boxes in [[self.a, self.b], [self.a, self.b, self.union, dict(self.b)],
                      [self.a, dict(self.b, x1=22), self.union]]:
            self.assertEqual(suppress_merged_plant(boxes), boxes)


class InsectConflictTests(unittest.TestCase):
    def test_nested_conflict_is_order_independent(self):
        a = dict(bbox=[30, 30, 70, 70], **{'class': 'Spider'})
        b = dict(bbox=[0, 0, 100, 100], **{'class': 'Cockroach'})
        c = dict(bbox=[110, 0, 180, 90], **{'class': 'Spider'})
        for boxes in ([a, b, c], [c, b, a]):
            self.assertEqual(reject_ambiguous_bugs(boxes), [c])

    def test_keep_neighbors_same_label_and_other_classes(self):
        a = {'class': 'Spider', 'bbox': [0, 0, 100, 100]}
        for label, box in [('Spider', a['bbox']), ('Cat', a['bbox']),
                           ('Cockroach', [35, 0, 135, 100]), ('Cockroach', [0, 0, 25, 25])]:
            boxes = [a, {'class': label, 'bbox': box}]
            self.assertEqual(reject_ambiguous_bugs(boxes), boxes)


@dataclass
class Config:
    conf: float = .4
    max_det: int = 1
    imgsz: int = 640


class SceneRouterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.main_path = (self.root / 'main.pt').resolve()
        self.main_path.write_bytes(b'main')
        self.config_path = self.root / 'profiles.json'
        self.profiles = {}
        for scene, path, label in [('lighter','main.pt','Lighter'),('plant','plant.pt','PottedPlant'),('pet','pet.pt','Cat')]:
            (self.root / path).write_bytes(scene.encode())
            self.profiles[scene] = dict(weights=path, allowed=[label], aliases={label.lower():label},
                                        validation='PUBLIC_BASELINE_ONLY_PICO_PENDING')
        self.config_path.write_text(json.dumps(self.profiles))
        self.loaded, self.calls = [], []
        def load(path):
            self.loaded.append(path.name)
            label = {'plant.pt':'pottedplant', 'pet.pt':'cat'}[path.name]
            return SimpleNamespace(names={0:label})
        def predict(model, image, device, config, classes):
            self.calls.append((model.names, config, classes))
            return [SimpleNamespace(names=model.names)]
        def decode(result):
            return [dict(class_id=0, **{'class':result.names[0]}, confidence=.9,x1=0,y1=0,x2=5,y2=5)]
        self.router = SceneRouter(SimpleNamespace(names={0:'lighter'}), self.main_path, self.config_path,
                                  predict, decode, Config(), 'cpu', loader=load)

    def infer(self, scene, frame_id=1):
        return self.router.infer(SimpleNamespace(scene=scene, frame_id=frame_id, image=None))[0]

    def test_insect_conflict_is_rejected_before_id_assignment_in_both_routes(self):
        self.config_path.write_text(json.dumps({"bugs": {
            "weights": "main.pt", "allowed": ["Spider", "Cockroach"],
            "validation": "DEV_REPLAY_ONLY_PICO_PENDING", "deduplicate_overlaps": True,
        }}))
        self.router.main_model.names = {0: "Spider", 1: "Cockroach"}
        def box(label, x, y, side):
            return {"class": label, "confidence": .87, "x1": x, "y1": y, "x2": x+side, "y2": y+side}
        conflict = [box("Spider", 30, 30, 40), box("Cockroach", 0, 0, 100)]
        separate = box("Spider", 110, 10, 75)
        for route in ("bugs", "discovery"):
            with self.subTest(route=route):
                self.router.decode = lambda _: [x.copy() for x in conflict]
                result = self.infer(route, 1)
                self.assertEqual(result["status"], "OK")
                self.assertEqual(result["detections"], [])
                self.router.decode = lambda _: [x.copy() for x in [separate, *reversed(conflict)]]
                surviving, = self.infer(route, 2)["detections"]
                self.assertEqual((surviving["target_scene"], surviving["x1"]), ("bugs", 110))
                self.router.decode = lambda _: [separate.copy(), conflict[1].copy()]
                restored = self.infer(route, 3)["detections"]
                self.assertEqual(len(restored), 2)
                self.assertEqual(surviving["instance_id"], restored[0]["instance_id"])

    def test_discovery_insect_conflicts_obey_class_thresholds_before_output_cap(self):
        self.config_path.write_text(json.dumps({
            "bugs": dict(weights="main.pt", allowed=["Cockroach", "Spider"],
                         confidence=.65, discovery_max_det=2),
            "pet": dict(weights="main.pt", allowed=["Cat"], confidence=.4, discovery_max_det=2),
        }))
        self.router.main_model.names = {0: "Spider", 1: "Cockroach", 2: "Cat"}
        def box(label, score, x=0):
            return {"class": label, "confidence": score, "x1": x, "y1": 0, "x2": x+50, "y2": 50}
        self.router.decode = lambda _: [box("Spider", .82), box("Cockroach", .64), box("Cat", .55)]
        first = self.infer("discovery", 1)
        self.assertEqual([d["class"] for d in first["detections"]], ["Spider", "Cat"])
        self.router.decode = lambda _: [box("Spider", .82), box("Cockroach", .75),
                                        box("Spider", .65, 70), box("Cat", .55)]
        second = self.infer("discovery", 2)
        self.assertEqual([(d["target_scene"], d["x1"]) for d in second["detections"]],
                         [("bugs", 70), ("pet", 0)])

    def test_size_is_local_to_profile_and_discovery_source(self):
        self.profiles['plant']['inference_size'] = 960
        self.config_path.write_text(json.dumps(self.profiles))
        self.router.prewarm('plant', None)
        for scene in ('plant', 'pet', 'discovery', 'discovery', 'discovery'):
            self.assertEqual(self.infer(scene)['status'], 'OK')
        self.assertEqual([cfg.imgsz for _, cfg, _ in self.calls], [960,960,640,640,960,640])
        self.assertEqual(self.router.config.imgsz, 640)

    def test_invalid_size_or_conflicting_shared_sizes(self):
        for size in [True, 960.0, '960', None, 0, 641, 992]:
            self.profiles['plant']['inference_size'] = size
            self.config_path.write_text(json.dumps(self.profiles))
            self.assertIn('Invalid inference size', self.infer('plant')['status'])
        self.profiles['plant'].update(inference_size=960, weights='pet.pt')
        self.config_path.write_text(json.dumps(self.profiles))
        self.assertIn('Conflicting inference sizes', self.infer('discovery')['status'])
        self.assertFalse(self.calls)

    def test_warmup_does_not_consume_ids_and_reconnect_resets_tracking(self):
        digest = self.router.prewarm('pet', None)
        self.assertFalse(self.router.trackers)
        first = self.infer('pet')
        self.assertEqual(first['weights_sha256'], digest)
        self.assertEqual(self.calls[0], self.calls[1])
        self.infer('discovery')
        self.assertIsNotNone(self.router.pool)
        self.router.end_session()
        self.assertIsNone(self.router.pool)
        self.assertFalse(self.router.trackers)
        self.router.prewarm('pet', None)
        count = len(self.loaded)
        second = self.infer('pet')
        self.assertNotEqual(first['detections'][0]['instance_id'], second['detections'][0]['instance_id'])
        self.assertEqual(len(self.loaded), count)

    def test_warmup_requires_local_weights_and_checks_drift(self):
        (self.root/'plant.pt').unlink()
        with self.assertRaisesRegex(ValueError, 'SCENE_NOT_CONFIGURED'):
            self.router.prewarm('plant', None)
        self.assertFalse(self.loaded)
        self.router.prewarm('pet', None)
        (self.root/'pet.pt').write_bytes(b'changed weight')
        self.assertTrue(self.infer('pet')['status'].startswith('MODEL_CHANGED_RESTART_REQUIRED'))
        self.assertEqual(len(self.calls), 1)

    def test_missing_scene_does_not_load_or_infer(self):
        self.assertTrue(self.infer('tree')['status'].startswith('SCENE_NOT_CONFIGURED'))
        self.assertEqual(self.loaded, [])
        self.assertEqual(self.calls, [])

    def test_switching_keeps_only_main_and_one_auxiliary(self):
        for frame, scene in enumerate(['plant','plant','pet','plant','discovery','discovery'],1):
            reply = self.infer(scene, frame)
            self.assertEqual(reply['status'], 'OK')
            self.assertFalse(reply['pose_available'])
            self.assertLessEqual(sum(path != self.main_path for path in self.router.models),1)
            self.assertLessEqual(len(self.router.models),2)
        self.assertEqual(self.loaded[:3], ['plant.pt','pet.pt','plant.pt'])
        self.assertEqual(len(self.calls),6, 'Discovery must run only one predictor per frame')

    def test_route_identity_validation_and_weights_change(self):
        first = self.infer('pet',1)
        second = self.infer('pet',2)
        self.assertEqual(second['model_validation'],'PUBLIC_BASELINE_ONLY_PICO_PENDING')
        self.assertEqual(second['detections'][0]['target_scene'],'pet')
        self.assertEqual(first['detections'][0]['instance_id'],second['detections'][0]['instance_id'])
        (self.root/'pet.pt').write_bytes(b'replacement with different size')
        failed = self.infer('pet',3)
        self.assertTrue(failed['status'].startswith('MODEL_CHANGED_RESTART_REQUIRED'))
        self.assertEqual(failed['detections'],[])
        self.assertEqual(len(self.calls),2)

    def test_park_target_keeps_id_across_brief_observation_dropout(self):
        with patch('scene_router.time.monotonic', side_effect=[10, 10.82, 12.5]):
            before = self.infer('plant', 1)['detections'][0]['instance_id']
            reacquired = self.infer('plant', 2)['detections'][0]['instance_id']
            expired = self.infer('plant', 3)['detections'][0]['instance_id']
        self.assertEqual(reacquired, before)
        self.assertNotEqual(expired, before)

    def test_v1_v2_packet_boundaries_and_unknown_profile(self):
        for scene_id in (None,0,4,7):
            header = bytes([1]) if scene_id is None else bytes([2,scene_id])
            data = io.BytesIO(b'PICF'+header+struct.pack('<IqIII',9,1000,64,48,3)+b'jpg'+b'NEXT')
            packet = read_packet(data.read)
            self.assertEqual(packet[4],b'jpg')
            self.assertEqual(packet[5],{None:None,0:'lighter',4:'room',7:'discovery'}[scene_id])
            self.assertEqual(data.read(),b'NEXT')
        with self.assertRaisesRegex(ValueError,'Unknown scene'):
            read_packet(io.BytesIO(b'PICF'+bytes([2,8])).read)


if __name__ == '__main__':
    unittest.main()
