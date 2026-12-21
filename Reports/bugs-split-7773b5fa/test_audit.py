from unittest import TestCase,main
from audit import classify,check
class Match(TestCase):
    def test_boundary_and_duplicate(self):
        gt=[['Spider',[0,0,10,10]]]
        box=['Spider',.5,[0,0,5,10]]
        self.assertEqual(classify(gt,[box,box],.5),('hit',1,.5))
        self.assertEqual(classify(gt,[box],.65),('below_threshold',0,0))
        self.assertEqual(classify([], [box],.5),('background_fp',1,None))
        self.assertEqual(classify([], [],.5),('clear',0,None))
    def test_misses(self):
        gt=[['Spider',[0,0,10,10]]]
        for why,boxes in [('class_swap',[['Cockroach',.7,[0,0,9,9]]]),
                          ('other_box',[['Cockroach',.7,[10,10,19,19]]]),
                          ('poor_box',[['Spider',.7,[0,0,3,10]]]),
                          ('no_returned_box',[])]:
            self.assertEqual(classify(gt,boxes,.5)[0],why)
    def test_split(self):
        for models in check().values():
            for result in models.values():
                self.assertEqual(len(result['rows']),24)
                self.assertEqual(sum(r[0]=='additional' for r in result['rows'].values()),8)
if __name__=='__main__':main()
