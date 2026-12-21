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
        self.tap=Witness(self.w,'pet')
        self.tap.observe(self.packet)

    def save(self,name,obj):
        (self.d/name).write_text(json.dumps(obj)+'\n',encoding='utf8')

    def test_context(self):
        self.assertEqual(check(self.d,self.w,'pet')['hand_context'],[])
        for ns,target,expected in [(100,'dog1',['Dog']),(101,'dog1',[]),(100,'cat2',[])]:
            self.save('hand-samples-x.jsonl',dict(scene='pet',spell_accepted=True,recognized=4,target_after=target,
                last_recorded_reply_frame_id=2,last_recorded_reply_capture_ns=ns,last_recorded_reply_age_seconds=.2))
            r=check(self.d,self.w,'pet')
            self.assertFalse(r['causal_selection_verified'])
            self.assertEqual(r['hand_context'][0]['classes_in_referenced_reply'],expected)
            self.assertLess(r['frames'][0]['rgb_mae'],r['frames'][0]['flipped_mae'])

    def test_source_link(self):
        source=dict(frame_id=2, capture_ns=100, sent_timestamp_ms=55, label='Dog')
        new=dict(frame_id=4, capture_ns=200, sent_timestamp_ms=66, label='Dog')
        self.tap.observe((4,66,*self.packet[2:]))
        def join(lock):
            self.save('hand-samples-x.jsonl',dict(scene='pet',spell_accepted=True,recognized=4,target_after='dog1',
                selection_source=lock,latest_source=new,last_recorded_reply_frame_id=2,
                last_recorded_reply_capture_ns=100,last_recorded_reply_age_seconds=.2))
            return check(self.d,self.w,'pet')['hand_context'][0]
        row=join(source)
        self.assertTrue(row['selection_source']['matched_stereo_reply'])
        self.assertFalse(row['latest_source']['matched_stereo_reply'])
        self.assertTrue(row['latest_source']['jpeg_sha256'])
        for bad in [dict(label='Cat'),dict(sent_timestamp_ms=56),dict(capture_ns=101),dict(frame_id=5)]:
            with self.assertRaises(ValueError): join(dict(source,**bad))

    def test_replaced_bytes(self):
        (self.w/'2-55.jpg').write_bytes(b'broken')
        with self.assertRaises(ValueError): check(self.d,self.w,'pet')

    def test_wrong_stamp(self):
        p=self.w/'wire.jsonl'
        p.write_text(json.dumps(dict(json.loads(p.read_text()),timestamp=56))+'\n')
        with self.assertRaises(ValueError): check(self.d,self.w,'pet')

    def test_duplicate(self):
        p=self.w/'wire.jsonl'
        p.write_bytes(p.read_bytes()*2)
        with self.assertRaises(ValueError): check(self.d,self.w,'pet')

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


    def test_scenes(self):
        import re
        from wire import LABELS
        from scene_protocol import SCENES
        script=Path(__file__).resolve().parents[2]/'Assets/Scripts/MagicMR/ParkController.cs'
        allowed=script.read_text(encoding='utf8').split('bool Allows(string cls)')[1].split('default:')[0]
        for scene,labels in LABELS.items():
            code=allowed.split('case ParkScenario.'+scene.title()+':')[1].split(';')[0]
            self.assertEqual(tuple(re.findall(r'cls=="([^"]+)"',code)),labels)
            with self.subTest(scene=scene):
                folder=self.d/scene
                witness=Witness(folder,scene)
                witness.observe((*self.packet[:5],'discovery'))
                self.assertFalse(list(folder.iterdir()))
                witness.observe((*self.packet[:5],scene))
                def load(name):return json.loads((self.d/name).read_bytes())
                self.save('poses.jsonl',dict(load('poses.jsonl'),scene_id=SCENES.index(scene)))
                for label in labels:
                    item={'instance_id':'target','class':'unknown','class_name':label}
                    reply=dict(load('100-reply.json'),scene=scene,detections=[item],status='OK')
                    self.save('100-reply.json',reply)
                    source=dict(frame_id=2,capture_ns=100,sent_timestamp_ms=55,label=label)
                    row=dict(scene=scene,spell_accepted=True,target_after='target',selection_source=source,
                             latest_source=source,last_recorded_reply_frame_id=2,
                             last_recorded_reply_capture_ns=100,last_recorded_reply_age_seconds=.1)
                    hand='hand-samples-x.jsonl'
                    (self.d/hand).write_text(''.join(json.dumps(dict(row,recognized=d))+'\n' for d in (1,2,4,8)))
                    result=check(self.d,folder,scene)
                    self.assertEqual(result['matched_action_counts'],dict.fromkeys('ABCD',1))
                    self.assertFalse(result['causal_selection_verified'])
                    self.save(hand,dict(row,recognized=4,selection_source={'frame_id':0}))
                    self.assertEqual(check(self.d,folder,scene)['matched_action_counts'],dict.fromkeys('ABCD',0))
                    for change in [dict(recognized=True),dict(recognized=3),
                                   dict(recognized=4,selection_source=dict(source,label='bad'))]:
                        self.save(hand,dict(row,**change))
                        with self.assertRaises(ValueError): check(self.d,folder,scene)
                    self.save(hand,dict(row,recognized=4))
                    for bad in [dict(status='ERROR'),dict(detections=[item,item]),dict(scene='discovery')]:
                        self.save('100-reply.json',dict(reply,**bad))
                        with self.assertRaises(ValueError): check(self.d,folder,scene)
                    self.save('100-reply.json',reply)
                    with self.assertRaises(ValueError): check(self.d,folder,'tree' if scene!='tree' else 'room')
        with self.assertRaises(ValueError):Witness(self.d/'unexpected','discovery')


    def test_preflight(self):
        from wire import preflight
        config = self.d / 'alternate.json'
        self.save(config.name, {'room':dict(weights=None)})
        args = ['--profiles', str(config), '--headless']
        with self.assertRaisesRegex(ValueError, 'SCENE_NOT_CONFIGURED'):
            preflight('room', args)
        def setup(labels):
            self.save(config.name, {'room':dict(weights='model.pt',allowed=labels)})
        setup(['chair'])
        with self.assertRaises(FileNotFoundError):
            preflight('room', args)
        (self.d / 'model.pt').write_bytes(b'test only')
        result = preflight('room', ['--profiles='+str(config)])
        self.assertEqual(result['configured'], ['chair'])
        self.assertIn('Lamp', result['unavailable'])
        self.assertEqual(result['validation'], 'UNVALIDATED')
        setup(['Cat'])
        with self.assertRaisesRegex(ValueError, 'No matching'):
            preflight('room', args)
        self.save('model.json', dict(sha256='bad'))
        with self.assertRaisesRegex(ValueError, 'MODEL_HASH_MISMATCH'):
            preflight('room', args)

    def test_picf_v2(self):
        import struct
        import sys
        from wire import LABELS
        with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[2] / 'object-detection-demo'), *sys.path]):
            from scene_protocol import SCENES, read_packet
        for scene in LABELS:
            for full in (False, True):
                class Service:
                    def read_pico_frame(conn, *, include_scene=False):
                        packet = read_packet(conn.read)
                        return packet if include_scene else packet[:5]
                folder = self.d / f'{scene}-{full}'
                attach(Service, Witness(folder, scene))
                jpeg = self.packet[4]
                for source in ('discovery', scene):
                    header = struct.pack('<4sBBIqIII', b'PICF', 2, SCENES.index(source),
                                         *self.packet[:4], len(jpeg))
                    result = Service.read_pico_frame(io.BytesIO(header + jpeg), include_scene=full)
                    expected = (*self.packet[:5], source)
                    self.assertEqual(result, expected if full else expected[:5])
                    if source == 'discovery':
                        self.assertFalse(list(folder.iterdir()))
                self.assertEqual((folder / '2-55.jpg').read_bytes(), jpeg)


if __name__=='__main__':
    unittest.main()
