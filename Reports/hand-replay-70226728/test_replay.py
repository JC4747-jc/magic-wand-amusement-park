import json,unittest
from replay import fixtures,replay,parse
from cross import reconcile,cross
import test_wire

class Checks(unittest.TestCase):
    def test_interventions(self):
        raw=fixtures()['lock-live-20261222-cat-occ736-r2']
        def change(seq,**fields):
            rows=[json.loads(l) for l in raw.decode('utf-8-sig').splitlines()]
            rows[seq-1].update(fields)
            return '\n'.join(map(json.dumps,rows)).encode()
        for bad in [change(1,sequence=0),change(1,sample_seconds=float('nan')),change(2,open=1)]:
            with self.assertRaises(ValueError):parse(bad)
        runs=replay(dict(original=raw,wrong=change(11,recognized=4),
                         ui=change(43,ui_capture_before=True),far=change(51,target_distance_m=.34),
                         lost=change(58,joints_fresh=False),pending=change(103,release_pending_before=True)))['sessions']
        self.assertEqual(runs['original']['replayed'],[[11,1],[43,2],[51,4],[58,8],[90,2],[103,8]])
        self.assertEqual(runs['wrong']['replayed'],runs['original']['replayed'])
        self.assertEqual(runs['wrong']['recognitionDifferences'],[[11,4,1]])
        for name,i in [('ui',43),('far',51),('lost',58),('pending',103)]:
            self.assertIn(i,runs[name]['reachDifferences'])
            self.assertNotIn(i,dict(runs[name]['replayed']))
    def test_pair(self):
        pair=test_wire.Pair()
        pair.setUp()
        self.addCleanup(pair.doCleanups)
        raw=fixtures()['lock-live-20261222-dog-occ736-r2']
        src=dict(frame_id=2,sent_timestamp_ms=55,capture_ns=100,label='Dog')
        rows=[json.loads(l) for l in raw.decode('utf-8-sig').splitlines()][:11]
        for r in rows:
            r.update(target_before='dog1',target_after='dog1',last_recorded_reply_frame_id=2,
                     last_recorded_reply_capture_ns=100,last_recorded_reply_age_seconds=.1)
        rows[-1].update(selection_source=src,latest_source=src)
        path=pair.d/'hand-samples-synthetic.jsonl'
        path.write_bytes('\n'.join(map(json.dumps,rows)).encode())
        result=cross(pair.d,pair.w,'pet')
        self.assertEqual(result['pairedRows'],[[11,'A']])
        self.assertFalse(result['physicalVerified'])
        with self.assertRaises(ValueError):reconcile(dict(hand_sha256='a'),dict(journal='b'))

if __name__=='__main__':unittest.main()
