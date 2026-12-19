import unittest
from source_boundary794 import audit, extended, canonical, out, json, sha
from bugs_source_candidate import build, target


class Boundary(unittest.TestCase):
    def test_red_links(self):
        def link(name):
            return extended(dict(author_profile="https://commons.wikimedia.org/w/index.php?title=User:"+name+"&redlink=1"))
        self.assertFalse(link("Abc") & link("Def"))
        self.assertTrue(link("Abc") & extended(dict(author_profile="https://commons.wikimedia.org/wiki/User:ABC")))

    def test_account(self):
        a = extended(dict(provenance_groups=["flickr-author-https://www.flickr.com/people/1@N00/"]))
        b = extended(dict(source_group="flickr:1@n00"))
        self.assertIn("flickr-account:"+sha(b"flickr-account:1@n00"), a & b)

    def test_actual_projection(self):
        a = audit()
        self.assertEqual(a, audit(True))
        self.assertFalse(a["blind_hits"] or a["supplement_dev"])
        self.assertEqual(a["train_valid"], [("bugs/oi-41eec28d727a251d", "bugs/commons-63872375",
                                             ["flickr-account", "name"])])
        self.assertEqual(a["candidate_train_count"], 634)
        self.assertEqual(a["candidate_valid_count"], 96)
        self.assertEqual(json.loads(canonical(a)), json.loads((out/"audit.json").read_bytes()))

    def test_lists(self):
        result = build()
        self.assertEqual(json.loads(canonical(result)), json.loads((out/"candidate.json").read_bytes()))
        folder = target.parent / result["folder"]
        config = json.loads((folder/"bugs.yaml").read_bytes())
        self.assertEqual(result["count"], {"train": 211, "valid": 16})
        for side, field in [("train", "train"), ("valid", "val")]:
            paths = (folder/config[field]).read_text(encoding="utf8").splitlines()
            expected = set((target/"bugs"/side/"images").glob("*.*"))
            actual = {p for p in expected if str(p) in paths}
            self.assertEqual(len(actual), len(paths))
            self.assertEqual({p.stem for p in expected-actual},
                             {"oi-41eec28d727a251d"} if side == "train" else set())


if __name__ == "__main__":
    unittest.main()
