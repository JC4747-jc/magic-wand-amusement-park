"""Temporary synthetic receipts only."""
from intake_six_review import intake, queue, json, Path
from tempfile import TemporaryDirectory
import unittest


class Intake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = queue()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def receipt(self, i=0, decision='fix', old=False, name='a', **changes):
        row = self.data['rows'][i]
        item = dict(image=row['image'], label=row['label'], decision=decision, note='private')
        item.update(changes)
        doc = dict(pin=self.data['previous' if old else 'pin'], entries={row['key']:item})
        path = self.root/name
        path.write_text(json.dumps(doc), encoding='utf8')
        return path

    def test_partial(self):
        a = self.receipt(20, 'ok', True)
        b = self.receipt(1, 'unsure', name='b')
        c = self.receipt(name='c')
        report = intake(self.data, [a,b,c,c])
        self.assertEqual(report['counts'], dict(ok=1, unsure=1, fix=1, missing=641))
        self.assertEqual([r['status'] for r in report['pending'][:3]], ['fix','unsure','missing'])
        self.assertNotIn('private', json.dumps(report))
        self.assertFalse(report['independent_review_verified'])

    def test_reject(self):
        for changes in [dict(old=True), dict(label='bad'), dict(image='bad'),
                        dict(decision='pass'), dict(note=[]), dict(extra=True)]:
            with self.assertRaises(ValueError):
                intake(self.data, [self.receipt(**changes)])
        with self.assertRaises(ValueError):
            intake(self.data, [self.receipt(),self.receipt(name='b',note='changed')])

    def test_corrupt(self):
        for raw in ['{"pin":1,"pin":1}', '{', '[]', ' '*8000001]:
            path = self.root/'f'
            path.write_text(raw)
            with self.assertRaises(ValueError):
                intake(self.data, [path])


if __name__ == '__main__':
    unittest.main()
