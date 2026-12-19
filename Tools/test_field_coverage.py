"""Use only synthetic review answers. No valid returns are written."""
import unittest
from tempfile import TemporaryDirectory
from field_coverage import Path,summary,reconcile,compare,canonical

class Checks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.queues,cls.labels,cls.stats=summary()

 def test_membership(self):
  self.assertEqual(len(self.labels),110)
  self.assertEqual(len(self.stats['coverage']),12)
  self.assertEqual(len(self.stats['unknown']),4)
  self.assertEqual(len(self.stats['background']),10)
  self.assertFalse(self.stats['source_hits'] or self.stats['within'])
  self.assertEqual(sum(t['boxes'] for t in self.stats['coverage'].values()),248)
  self.assertEqual(self.stats['coverage']['couch']['room_extra'],7)
  self.assertEqual(self.stats['coverage']['couch']['images'],12)
  self.assertEqual(len(self.labels['room/commons-32817739']),2)

 def test_matching(self):
  a=['chair',0,0,10,10]
  b=['chair',3,0,13,10]
  c=['chair',0,0,7,10]
  answer=lambda *xs:dict(status='positive' if xs else 'negative',boxes=list(xs))
  self.assertEqual(compare([a,b],answer(b,a))['status'],'same_coordinates')
  r=compare([a,b],answer(a,c))
  self.assertEqual(len(r['matches']),2)
  self.assertEqual(r['status'],'adjudicate')
  self.assertEqual(compare([a],answer(a,a))['unmatched_review'],[0])
  self.assertEqual(compare([a],answer(['bed',0,0,10,10]))['unmatched_original'],[0])
  self.assertEqual(compare([a],answer(['chair',0,0,5,10]))['matches'][0]['iou'],.5)
  self.assertEqual(compare([],answer())['status'],'same_coordinates')
  self.assertEqual(compare(None,answer())['status'],'new_annotation')
  self.assertEqual(compare([a],answer())['status'],'adjudicate')
  self.assertEqual(compare([a],dict(status='hold',boxes=[a])),dict(status='hold',submitted=[a]))

 def test_three_queues(self):
  with TemporaryDirectory() as d:
   files=[]
   for q in self.queues:
    doc=dict(version=q['version'],reviewer='fixture',answers={t['hash']:dict(status='hold',boxes=[]) for t in q['mapping']})
    f=Path(d)/q['version']
    f.write_bytes(canonical(doc))
    files.append(f)
   run=lambda paths:reconcile(self.queues,self.labels,paths)
   for mask in range(8):
    selected=[p for i,p in enumerate(files) if mask&(1<<i)]
    result=run(selected[::-1])
    self.assertEqual(result['pending'],[p.name for p in files if p not in selected])
    self.assertFalse(result['approved'])
    self.assertEqual(sum(v['counts']['hold'] for v in result['results'].values()),
                     sum(n for i,n in enumerate([92,12,6]) if mask&(1<<i)))
   answer=doc['answers'][self.queues[2]['mapping'][0]['hash']]
   answer.update(status='positive',boxes=[['couch',1,1,20,20]])
   f.write_bytes(canonical(doc))
   self.assertEqual(run([f])['results'][f.name]['counts']['adjudicate'],1)
   answer['boxes'][0][0]='Tree'
   f.write_bytes(canonical(doc))
   with self.assertRaises(ValueError):run([f])
   answer['boxes'][0][0]='couch'
   f.write_bytes(canonical(doc))
   with self.assertRaises(ValueError):run(files+files)
   doc['answers'].popitem()
   f.write_bytes(canonical(doc))
   with self.assertRaises(ValueError):run(files)
   f.write_bytes(b'{"version":"1","version":"2"}')
   with self.assertRaises(ValueError):run(files)

if __name__=='__main__':unittest.main()

