"""Synthetic decoder tests only. Real weights are exercised by replay_overlap.py."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from dataclasses import dataclass
from scene_router import SceneRouter, suppress_partial_dogs
from scene_protocol import load_profile, suppress_overlaps


@dataclass
class Config:
    conf: float = .399
    max_det: int = 8


def box(x, c=.9, label='Spider', width=10):
    return dict(x1=x,x2=x+width,y1=0,y2=10,confidence=c,**{'class':label})


class Policy(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.path = root/'profiles.json'
        weight = root/'shared.pt'
        weight.write_bytes(b'synthetic')
        self.config = dict(bugs=dict(weights=weight.name,allowed=['Spider'],aliases={'arachnid':'Spider'},
                                     deduplicate_overlaps=True),
                           pet=dict(weights=weight.name,allowed=['Cat']))
        self.path.write_text(json.dumps(self.config))
        model = SimpleNamespace(names={0:'arachnid',1:'Cat'})
        self.router = SceneRouter(model,weight,self.path,lambda *args:[None],
            lambda _: self.boxes,Config(),'cpu')

    def infer(self,scene,idx,boxes):
        self.boxes=boxes
        r,_=self.router.infer(SimpleNamespace(scene=scene,frame_id=idx,image=None))
        self.assertEqual(r['status'],'OK')
        return r['detections']

    def test_validation(self):
        for scene,value in [('bugs',1),('bugs','false'),('bugs',None),('pet',True)]:
            self.config[scene]['deduplicate_overlaps']=value
            self.path.write_text(json.dumps(self.config))
            with self.assertRaisesRegex(ValueError,'overlap policy'):
                load_profile(scene,self.path)

    def test_threshold_and_greedy(self):
        a,b,c=box(0,.8),box(3,.7),box(6,.6)
        self.assertEqual(suppress_overlaps([c,b,a],{'Spider'}),[c,a])
        self.assertEqual(len(suppress_overlaps([a,box(0,width=5)],{'Spider'})),2)
        self.assertEqual(len(suppress_overlaps([a,box(0,label='Cockroach')],{'Spider','Cockroach'})),2)

    def test_shared_discovery(self):
        out=self.infer('discovery',1,[box(0),box(1,.95,'arachnid'),box(0,label='Cat'),box(1,label='Cat')])
        self.assertEqual([d['target_scene'] for d in out],['bugs','pet','pet'])
        self.assertEqual(out[0]['confidence'],.95)
        self.assertEqual(len(self.infer('pet',2,[box(0,label='Cat'),box(1,label='Cat')])),2)

    def test_two_tracks_dropout_and_expiry(self):
        with patch('scene_router.time.monotonic',side_effect=[1,1.1,1.2,1.3,3]):
            first=self.infer('bugs',1,[box(0),box(1,.6),box(25)])
            self.assertEqual(len(self.router.trackers['bugs'].tracks),2)
            ids=[d['instance_id'] for d in first]
            self.assertEqual(len(set(ids)),2)
            self.assertFalse(self.infer('bugs',2,[]))
            self.assertFalse(self.infer('bugs',2,[box(0)]))
            later=self.infer('bugs',3,[box(24),box(1),box(2,.4)])
            self.assertEqual([d['instance_id'] for d in later],ids[::-1])
            self.assertNotIn(self.infer('bugs',4,[box(1)])[0]['instance_id'],ids)

    def test_pet_partial_on_direct_and_discovery(self):
        self.config['pet']['allowed'].append('Dog')
        self.path.write_text(json.dumps(self.config))
        self.router.main_model.names[2]='Dog'
        for scene in ('pet','discovery'):
            boxes=[box(3,.47,'Dog',7),box(0,.58,'Dog'),box(12,.8,'Dog')]
            result=self.infer(scene,1,boxes)
            self.assertEqual([x['x1'] for x in result],[0,12])
            self.assertEqual(len({x['instance_id'] for x in result}),2)
            self.assertTrue(all(x['target_scene']=='pet' for x in result))

    def test_partial_dog_boundaries(self):
        full=dict(bbox=[0,0,100,100],confidence=.8,**{'class':'Dog'})
        small=dict(full,bbox=[30,0,100,100],confidence=.6)
        for order in ([small,full],[full,small]):
            self.assertEqual(suppress_partial_dogs(order),[full])
        for other in [dict(small,confidence=.8),dict(small,confidence=.9),
                      dict(small,**{'class':'Cat'}),dict(small,bbox=[25,0,105,100]),
                      dict(small,bbox=[10,10,90,90]),dict(small,bbox=[50,0,100,100]),
                      dict(small,bbox=[0,0,0,100]),dict(small,bbox=[70,0,170,100])]:
            self.assertEqual(suppress_partial_dogs([full,other]),[full,other])

