import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from join import check, PROFILES, GESTURES, ROUTES
from wire import Witness, attach


class Pair(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.w = self.d/'private'
        pose = lambda x: dict(position=dict(x=x,y=0,z=0),rotation=dict(x=0,y=0,z=0,w=1))
        k = dict(x=430.2,y=432.54,z=315.5,w=243)
        geometry = dict(width=640,height=480,baseline_m=.06)
        self.save('device-calibration.json', dict(**geometry,left_intrinsics=k,right_intrinsics=k,
                   left_camera_to_headset=pose(-.03),right_camera_to_headset=pose(.03)))
        self.save('pairs.jsonl',dict(width=640,height=480,baseline=.06,left_ns=100,right_ns=101,left='100-left.gray',
                  right='100-right.gray',left_rgba='100-left.rgba',cameraPose=pose(-.03),intrinsics=k))
        self.save('poses.jsonl',dict(capture_ns=100,frame_id=2,head=pose(0),camera=pose(-.03),
                  scene_id=7,sent_timestamp_ms=55))
        self.save('100-reply.json',dict(frame_id=2,timestamp=55,width=640,height=480,status='OK',
                  scene='discovery',detections=[dict(instance_id='dog1',**{'class':'Dog'})]))
        gray=bytes(640*240)+bytes([255])*(640*240)
        for eye in ['left','right']:
            (self.d/f'100-{eye}.gray').write_bytes(gray)
        im=Image.frombytes('L',(640,480),gray)
        (self.d/'100-left.rgba').write_bytes(im.convert('RGBA').tobytes())
        b=io.BytesIO()
        im.convert('RGB').save(b,'JPEG',quality=90)
        self.packet=(2,55,640,480,b.getvalue(),'discovery')
        self.tap=Witness(self.w)
        self.tap.observe(self.packet)

    def save(self,name,obj):
        (self.d/name).write_text(json.dumps(obj)+'\n',encoding='utf8')

    def bind(self):
        self.payload=dict(frame_id=2,timestamp=55,width=640,height=480,status='OK',scene='discovery',
            detections=[dict(instance_id='pot',target_scene='plant',confidence=.8,**{'class':'PottedPlant'})])
        self.save('100-reply.json',self.payload)
        self.save('private/2-55.json',self.payload)
        self.ref=dict(frame_id=2,capture_ns=100,sent_timestamp_ms=55,label='PottedPlant')
        self.hand=dict(schema=1,sequence=1,scene='plant',spell_accepted=True,recognized=2,target_after='pot',
                       selection_source=self.ref,latest_source=self.ref)
        self.save('hand-samples-x.jsonl',self.hand)

    def test_match(self):
        self.bind()
        r=check(self.d,self.w)
        self.assertFalse(r['device_accepted'])
        self.assertTrue(r['events'][0]['both_stereo'])
        self.assertEqual(r['events'][0]['action'],'B')

    def test_profiles(self):
        self.assertEqual(ROUTES,{'pet','plant','tree','room','bugs','statue'})
        for route in ROUTES:
            for label in PROFILES[route]['allowed']:
                self.bind()
                h=dict(self.hand, scene=route)
                self.ref['label']=label
                self.payload['detections'][0].update({'target_scene':route,'class':label})
                self.save('private/2-55.json',self.payload)
                self.save('100-reply.json',self.payload)
                rows=[dict(h,recognized=k,sequence=i) for i,k in enumerate([1,2,4,8],1)]
                (self.d/'hand-samples-x.jsonl').write_text('\n'.join(map(json.dumps,rows)))
                result=check(self.d,self.w)
                self.assertEqual([r['action'] for r in result['events']],list('ABCD'))
                self.assertTrue(all(r['both_stereo'] for r in result['events']))

    def test_missing(self):
        self.bind()
        self.hand['selection_source']=dict(frame_id=0)
        self.save('hand-samples-x.jsonl',self.hand)
        self.assertFalse(check(self.d,self.w)['events'][0]['both_stereo'])

    def test_no_evidence(self):
        self.bind()
        self.hand=dict(self.hand,selection_source=None,latest_source=None)
        self.save('hand-samples-x.jsonl',self.hand)
        self.assertFalse(check(self.d,self.w)['events'][0]['both_stereo'])

    def test_unsampled(self):
        self.bind()
        self.tap.observe((4,66,*self.packet[2:]))
        self.save('private/4-66.json',dict(self.payload,frame_id=4,timestamp=66))
        self.hand['latest_source']=dict(self.ref,frame_id=4,capture_ns=200,sent_timestamp_ms=66)
        self.save('hand-samples-x.jsonl',self.hand)
        row=check(self.d,self.w)['events'][0]
        self.assertTrue(row['selected']['stereo'])
        self.assertFalse(row['latest']['stereo'])
        self.assertFalse(row['both_stereo'])

    def test_reject(self):
        self.bind()
        for update in [dict(target_after='wrong'),dict(sequence=2),dict(recognized=7),dict(scene='pet'),
                       dict(selection_source=dict(self.ref,capture_ns=101)),dict(latest_source=dict(self.ref,sent_timestamp_ms=56))]:
            self.save('hand-samples-x.jsonl',dict(self.hand,**update))
            with self.assertRaises(ValueError):check(self.d,self.w)
        self.bind()
        det=self.payload['detections'][0]
        for update in [dict(status='FAIL'),dict(detections=[det,det]),dict(detections=[dict(det,confidence=.3)]),
                       dict(detections=[dict(det,target_scene='tree')])]:
            for path in ['private/2-55.json','100-reply.json']:
                self.save(path,dict(self.payload,**update))
            with self.assertRaises(ValueError):check(self.d,self.w)
        self.bind()
        self.save('private/2-55.json',dict(self.payload,status='FAIL'))
        with self.assertRaises(ValueError):check(self.d,self.w)

    def test_send(self):
        class Fake:
            read_pico_frame=lambda conn,include_scene: self.packet
            serve_client=lambda conn:conn.sendall(data)
        class Socket:
            def sendall(inner,b):self.assertEqual(b,data)
        data=json.dumps(dict(scene='discovery',frame_id=2,timestamp=55)).encode()
        attach(Fake,self.tap)
        Fake.serve_client(Socket())
        self.assertEqual((self.w/'2-55.json').read_bytes(),data)
        Fake.serve_client(Socket())
        self.assertTrue(self.tap.closed)

    def test_replaced_bytes(self):
        self.bind()
        (self.w/'2-55.jpg').write_bytes(b'broken')
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_wrong_stamp(self):
        self.bind()
        p=self.w/'wire.jsonl'
        p.write_text(json.dumps(dict(json.loads(p.read_text()),timestamp=56))+'\n')
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_duplicate(self):
        self.bind()
        p=self.w/'wire.jsonl'
        p.write_bytes(p.read_bytes()*2)
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_other_scene_and_limit(self):
        self.tap.observe((3,60,640,480,b'ignore','room'))
        with patch('wire.LIMIT',1):
            self.tap.observe((4,70,640,480,b'over','discovery'))
        self.assertTrue(self.tap.closed)
        self.assertEqual(len(list(self.w.glob('*.jpg'))),1)

    def test_io_failure_keeps_inference(self):
        class Fake:
            serve_client=lambda conn:None
            read_pico_frame=lambda conn,include_scene: self.packet
        attach(Fake,self.tap)
        self.tap.keys.clear()
        with patch('wire.shutil.disk_usage',side_effect=OSError('fixture')):
            self.assertEqual(Fake.read_pico_frame(None,include_scene=True),self.packet)
        self.assertTrue(self.tap.closed)


if __name__=='__main__':
    unittest.main()
