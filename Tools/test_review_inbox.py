"""Temporary metadata fixtures only, never saved to an actual reviewer inbox."""
import json,tempfile,unittest
from pathlib import Path
from check_review_inbox import inspect,metadata,validate

class Checks(unittest.TestCase):
    def test_inbox(self):
        names,meta=metadata()
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            self.assertTrue(all(x['state']=='missing' for x in inspect(folder).values()))
            for filename,q in meta.items():
                answers={r['hash']:dict(status='hold',boxes=[]) for r in q['mapping']}
                raw=json.dumps(dict(version=q['version'],reviewer='temporary-fixture',answers=answers)).encode()
                (folder/filename).write_bytes(raw)
                entry=inspect(folder)[filename]
                self.assertEqual(entry['state'],'format_checked_only')
                self.assertEqual(entry['counts'],{'hold':len(answers)})
                self.assertFalse(entry['approved'])
                for other in meta.values():
                    if other is not q:
                        with self.assertRaises(ValueError):validate(raw,other,names)
                for bad in [raw[:-1],raw[:-1]+b',"approved":true}',raw[:-1]+b',"answers":{}}',b' '*2000001]:
                    with self.assertRaises(ValueError):validate(bad,q,names)
            (folder/'field-blind-review.json').write_bytes(b'{}')
            states=inspect(folder)
            self.assertEqual(states['field-blind-review.json']['state'],'invalid')
            self.assertEqual(sum(s['state']=='format_checked_only' for s in states.values()),2)
if __name__=='__main__':unittest.main()

