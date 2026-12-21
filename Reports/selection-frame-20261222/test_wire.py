import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from join import check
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
                  scene_id=6,sent_timestamp_ms=55))
        self.save('100-reply.json',dict(frame_id=2,timestamp=55,width=640,height=480,status='OK',
                  scene='pet',detections=[dict(instance_id='dog1',**{'class':'Dog'})]))
        gray=bytes(640*240)+bytes([255])*(640*240)
        for eye in ['left','right']:
            (self.d/f'100-{eye}.gray').write_bytes(gray)
        im=Image.frombytes('L',(640,480),gray)
        (self.d/'100-left.rgba').write_bytes(im.convert('RGBA').tobytes())
        b=io.BytesIO()
        im.convert('RGB').save(b,'JPEG',quality=90)
        self.packet=(2,55,640,480,b.getvalue(),'pet')
        self.tap=Witness(self.w)
        self.tap.observe(self.packet)

    def save(self,name,obj):
        (self.d/name).write_text(json.dumps(obj)+'\n',encoding='utf8')

    def test_context(self):
        self.assertEqual(check(self.d,self.w)['hand_context'],[])
        for ns,target,expected in [(100,'dog1',['Dog']),(101,'dog1',[]),(100,'cat2',[])]:
            self.save('hand-samples-x.jsonl',dict(scene='pet',spell_accepted=True,target_after=target,
                last_recorded_reply_frame_id=2,last_recorded_reply_capture_ns=ns,last_recorded_reply_age_seconds=.2))
            r=check(self.d,self.w)
            self.assertFalse(r['causal_selection_verified'])
            self.assertEqual(r['hand_context'][0]['classes_in_referenced_reply'],expected)
            self.assertLess(r['frames'][0]['rgb_mae'],r['frames'][0]['flipped_mae'])

    def test_source_link(self):
        source=dict(frame_id=2, capture_ns=100, sent_timestamp_ms=55, label='Dog')
        new=dict(frame_id=4, capture_ns=200, sent_timestamp_ms=66, label='Dog')
        self.tap.observe((4,66,*self.packet[2:]))
        def join(lock):
            self.save('hand-samples-x.jsonl',dict(scene='pet',spell_accepted=True,target_after='dog1',
                selection_source=lock,latest_source=new,last_recorded_reply_frame_id=2,
                last_recorded_reply_capture_ns=100,last_recorded_reply_age_seconds=.2))
            return check(self.d,self.w)['hand_context'][0]
        row=join(source)
        self.assertTrue(row['selection_source']['matched_stereo_reply'])
        self.assertFalse(row['latest_source']['matched_stereo_reply'])
        self.assertTrue(row['latest_source']['jpeg_sha256'])
        for bad in [dict(label='Cat'),dict(sent_timestamp_ms=56),dict(capture_ns=101),dict(frame_id=5)]:
            with self.assertRaises(ValueError): join(dict(source,**bad))

    def test_replaced_bytes(self):
        (self.w/'2-55.jpg').write_bytes(b'broken')
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_wrong_stamp(self):
        p=self.w/'wire.jsonl'
        p.write_text(json.dumps(dict(json.loads(p.read_text()),timestamp=56))+'\n')
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_duplicate(self):
        p=self.w/'wire.jsonl'
        p.write_bytes(p.read_bytes()*2)
        with self.assertRaises(ValueError): check(self.d,self.w)

    def test_other_scene_and_limit(self):
        self.tap.observe((3,60,640,480,b'ignore','room'))
        with patch('wire.LIMIT',1):
            self.tap.observe((4,70,640,480,b'over','pet'))
        self.assertTrue(self.tap.closed)
        self.assertEqual(len(list(self.w.glob('*.jpg'))),1)

    def test_io_failure_keeps_inference(self):
        class Fake:
            read_pico_frame=lambda conn,include_scene: self.packet
        attach(Fake,self.tap)
        self.tap.keys.clear()
        with patch('wire.shutil.disk_usage',side_effect=OSError('fixture')):
            self.assertEqual(Fake.read_pico_frame(None,include_scene=True),self.packet)
        self.assertTrue(self.tap.closed)


if __name__=='__main__':
    unittest.main()
