"""Synthetic receipt checks. No saved review decisions."""
from tempfile import TemporaryDirectory
import unittest
from review_joint_725 import load,receipts,Path,json

class JointReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load()
        cls.a,cls.b=cls.data.values()
    def export(self,d,**kw):
        r=d['rows'][0]
        e=dict(image=r['image'],label=r['label'],decision='ok',note='TEST')
        e.update(kw)
        return dict(pin=d['pin'],entries={r['key']:e})
    def read(self,*docs):
        with TemporaryDirectory() as tmp:
            files=[]
            for i,doc in enumerate(docs):
                path=Path(tmp)/str(i)
                path.write_text(doc if isinstance(doc,str) else json.dumps(doc),encoding='utf-8-sig')
                files.append(path)
            return receipts(self.data,files)
    def test_merge(self):
        a,b=self.export(self.a),self.export(self.b,decision='fix')
        summaries,result=self.read(a,b,a)
        self.assertEqual(sorted(result.values()),['fix','ok'])
        self.assertEqual(sum(c['missing'] for v in summaries.values() for c in v['counts'].values()),723)
        self.assertFalse(any(v['independent_review_verified'] for v in summaries.values()))
    def test_reject(self):
        a=self.export(self.a)
        for bad in [dict(a,pin='old'),dict(a,pin=self.b['pin']),self.export(self.a,image='x'),
                    self.export(self.a,label='x'),self.export(self.a,decision='yes'),self.export(self.a,note=1),
                    self.export(self.a,decision='unsure'),'{"pin":"x","pin":"y"}']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                self.read(a,bad)
if __name__=='__main__':unittest.main()

