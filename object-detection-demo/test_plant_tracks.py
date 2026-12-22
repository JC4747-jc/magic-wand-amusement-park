"""Synthetic IoU tests. Use recorded replies separately for real detections."""
import unittest
from scene_protocol import InstanceTracker


class TrackRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.track = InstanceTracker(ttl=1.5)

    def frame(self, index, spans, label='PottedPlant'):
        boxes = [dict(x1=x, x2=y, y1=0, y2=100, confidence=.8,
                      **{'class': label}) for x, y in spans]
        found = self.track.assign(boxes, index, index * .05)
        ids = [d['instance_id'] for d in found]
        self.assertEqual(len(ids), len(set(ids)))
        return ids

    def test_spanning_box_does_not_break_two_clear_matches(self):
        a, b, third = (0, 100), (100, 200), (300, 400)
        first = self.frame(1, [a,b,third])
        self.assertEqual(first, self.frame(2, [a,b,third,(0,200)])[:3])
        for i in range(3, 20):
            self.assertEqual(first[::-1], self.frame(i, [third,b,a]))

    def test_real_merge_then_split_requires_fresh_selection(self):
        a, b, third = (0, 100), (100, 200), (300, 400)
        first = self.frame(1, [a,b,third])
        merged = self.frame(2, [(0,200),third])
        self.assertNotIn(merged[0],first)
        split = self.frame(3, [a,b,third])
        self.assertEqual(first[2],split[2])
        self.assertTrue(set(split[:2]).isdisjoint(first+merged))
        self.assertEqual(split, self.frame(4, [a,b,third]))

    def test_no_exemption_for_weak_matches(self):
        old = self.frame(1, [(0,100),(100,200),(0,200)])
        new = self.frame(2, [(30,100),(100,170)])
        self.assertTrue(set(new).isdisjoint(old))
        self.assertEqual(new, self.frame(3, [(30,100),(100,170)]))

    def test_no_reuse_when_pots_overlap(self):
        spans=[(0,130),(70,200)]
        old=self.frame(1, spans+[(0,200)])
        self.assertTrue(set(self.frame(2, spans)).isdisjoint(old))

    def test_unambiguous_third_returns_before_timeout(self):
        pots=[(0,100),(100,200),(0,200)]
        ids=self.frame(1,pots)
        self.assertEqual(ids[:2],self.frame(2,pots[:2]))
        self.assertEqual(ids,self.frame(3,pots))
        self.assertEqual([], self.frame(3,pots))
        self.assertTrue(set(self.frame(40,pots)).isdisjoint(ids))

    def test_other_classes_keep_previous_policy(self):
        spans=[(0,100),(100,200)]
        for label in ['Cat','Dog','Tree','Spider','chair','Statue']:
            self.setUp()
            old=self.frame(1,spans+[(0,200)],label)
            self.assertTrue(set(self.frame(2,spans,label)).isdisjoint(old))
