import unittest,tempfile,json
from pathlib import Path
from agreement import compare,metadata,references,process

class Tests(unittest.TestCase):
    def test_references(self):
        names,qs=metadata()
        for f,q in qs.items():
            refs=references(f,q,names)
            self.assertEqual((len(refs),sum(v is None for v in refs.values()),sum(len(v or []) for v in refs.values())),
                {92:(92,4,224),12:(12,0,17),6:(6,0,7)}[len(q['mapping'])])
    def test_matching(self):
        def box(x):return ['Cat',x,0,x+12,10]
        def run(ref,*boxes):
            return compare(ref,dict(status='positive' if boxes else 'negative',boxes=boxes))
        self.assertEqual(run([box(4),box(0)],box(0),box(8)),'consistent')
        self.assertEqual(run([box(4),box(0)],box(8),box(0)),'consistent')
        self.assertEqual(run([box(0),box(1)],box(1),box(10)),'location')
        self.assertEqual(run([box(0)],['Dog',0,0,12,10]),'class')
        self.assertEqual(run([box(0)]),'count')
        self.assertEqual(run([],box(0)),'count')
        self.assertEqual(run([]),'consistent')
        self.assertEqual(run(None),'no_reference')
        self.assertEqual(compare([],dict(status='hold',boxes=[])),'hold')
    def test_partial_and_invalid(self):
        _,qs=metadata()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            for f,q in qs.items():
                answers={r['hash']:dict(status='hold',boxes=[]) for r in q['mapping']}
                (p/f).write_text(json.dumps(dict(version=q['version'],answers=answers,reviewer='fixture')))
                report=process(p)
                self.assertFalse(report['approved'] or report['independence_verified'])
                self.assertEqual(report['batches'][f]['rows'],dict.fromkeys(answers,'hold'))
            (p/f).write_bytes(b'{}')
            with self.assertRaises(ValueError):process(p)

if __name__=='__main__':unittest.main()
