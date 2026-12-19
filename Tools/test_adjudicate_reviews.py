import unittest
from copy import deepcopy
from adjudicate_reviews import prepare, resolve, canonical


class Decisions(unittest.TestCase):
    def setUp(self):
        self.names = {"room": ["chair", "table"]}
        self.a = ["chair", 1, 2, 7, 9]
        b = ["chair", 2, 2, 8, 9]
        self.q = dict(version="demo", mapping=[
            dict(hash=h, key="room/"+h, size=[10, 10]) for h in "abcdef"])
        self.refs = dict(zip(["room/"+h for h in "abcdef"],
                             [[self.a, b], None, [], [self.a], [b], [b]]))
        self.raw = canonical(dict(version="demo", reviewer="One", answers={
            h: dict(status=status, boxes=boxes) for h, status, boxes in [
                ("a", "positive", [b, self.a]), ("b", "negative", []),
                ("c", "positive", [self.a]), ("d", "negative", []),
                ("e", "hold", [b]), ("f", "positive", [["table", 2, 2, 8, 9]])]}))
        self.packet = prepare(self.raw, self.q, self.names, self.refs)
        self.doc = deepcopy(self.packet["template"])
        self.doc["adjudicator"] = "Two"
        for h, choice in zip("bcdf", ["review", "original", "hold", "corrected"]):
            self.doc["decisions"][h].update(choice=choice, reason="fixture")
        self.doc["decisions"]["f"]["boxes"] = [self.a]

    def run_doc(self):
        return resolve(self.packet, canonical(self.doc), self.names)

    def test_isolation(self):
        result = self.run_doc()
        self.assertEqual(result["same"], ["a"])
        self.assertEqual(set(result["held"]), {"d", "e"})
        self.assertEqual(set(result["records"]), set("bcf"))
        self.assertEqual([result["records"][h]["boxes"] for h in "bcf"], [[], [], [self.a]])
        self.assertFalse(result["approved"] or result["independent_review_verified"])

    def test_binding(self):
        for key in self.doc["binding"]:
            with self.subTest(key=key):
                self.doc["binding"][key] += "x"
                self.assertRaises(ValueError, self.run_doc)
                self.doc["binding"][key] = self.doc["binding"][key][:-1]

    def test_held_cannot_reenter(self):
        items = self.doc["decisions"]
        items["e"] = items.pop("b")
        self.assertRaises(ValueError, self.run_doc)

    def test_unknown_not_negative(self):
        self.doc["decisions"]["b"]["choice"] = "original"
        self.assertRaises(ValueError, self.run_doc)

    def test_reason_and_identity(self):
        self.doc["adjudicator"] = " ONE "
        self.assertRaises(ValueError, self.run_doc)
        self.doc["adjudicator"] = "Two"
        self.doc["decisions"]["c"]["reason"] = " "
        self.assertRaises(ValueError, self.run_doc)

    def test_bad_geometry(self):
        for boxes in [[self.a, self.a], [["chair", 0, 0, 11, 4]],
                      [["other", 1, 1, 2, 2]], [["chair", True, 1, 3, 3]]]:
            self.doc["decisions"]["f"]["boxes"] = boxes
            self.assertRaises((AssertionError, ValueError, RuntimeError), self.run_doc)

    def test_duplicate(self):
        raw = canonical(self.doc).replace(b'"adjudicator":', b'"adjudicator":"Bad","adjudicator":')
        self.assertRaises((AssertionError, ValueError, RuntimeError), resolve, self.packet, raw, self.names)


if __name__ == "__main__":
    unittest.main()
