import unittest,json
from pixels import audit,check,sha,compare,cv2,np
import test_wire

class PixelCase(unittest.TestCase):
    def setUp(self):
        fixture=test_wire.Pair()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        fixture.bind()
        self.f=fixture
        self.rgba=(fixture.d/'100-left.rgba').read_bytes()

    def put(self,raw):
        p=self.f.w/'wire.jsonl'
        (self.f.w/'2-55.jpg').write_bytes(raw)
        p.write_text(json.dumps(dict(json.loads(p.read_bytes()),sha256=sha(raw)))+'\n')

    def encode(self,view,q=90):
        ok,buf=cv2.imencode('.jpg',view,[cv2.IMWRITE_JPEG_QUALITY,q])
        self.assertTrue(ok)
        return buf.tobytes()

    def test_exact(self):
        x=audit(self.f.d,self.f.w)
        self.assertEqual(x['review_frames'],[])
        self.assertTrue(x['events'][0]['both_exact'])
        self.assertFalse(x['device_accepted'])

    def test_flipped(self):
        img=np.frombuffer(self.rgba,np.uint8).reshape(480,640,4)
        self.put(self.encode(img[::-1,:,:3]))
        self.assertTrue(check(self.f.d,self.f.w)['events'][0]['both_stereo'])
        x=audit(self.f.d,self.f.w)
        self.assertEqual(x['frames'][2]['state'],'flipped')
        self.assertFalse(x['events'][0]['both_exact'])

    def test_different_frame(self):
        self.put(self.encode(np.full((480,640,3),75,np.uint8)))
        x=audit(self.f.d,self.f.w)
        self.assertEqual(x['review_frames'],[2])
        self.assertEqual(x['frames'][2]['state'],'review')
        self.assertFalse(x['events'][0]['both_exact'])

    def test_quality(self):
        img=np.frombuffer(self.rgba,np.uint8).reshape(480,640,4)
        self.put(self.encode(img[:,:,:3],70))
        self.assertEqual(audit(self.f.d,self.f.w)['frames'][2]['state'],'review')

    def test_dimensions(self):
        self.put(self.encode(np.zeros((240,320,3),np.uint8)))
        with self.assertRaises(ValueError):audit(self.f.d,self.f.w)

    def test_ambiguous(self):
        img=np.full((480,640,4),127,np.uint8)
        self.assertEqual(compare(img.tobytes(),self.encode(img[:,:,:3]))['state'],'ambiguous')

    def test_no_selection(self):
        self.f.save('hand-samples-x.jsonl',dict(self.f.hand,selection_source=None))
        self.assertFalse(audit(self.f.d,self.f.w)['events'][0]['both_exact'])

    def test_unsampled(self):
        f=self.f
        f.tap.observe((4,66,*f.packet[2:]))
        f.save('private/4-66.json',dict(f.payload,frame_id=4,timestamp=66))
        f.save('hand-samples-x.jsonl',dict(f.hand,latest_source=dict(f.ref,frame_id=4,capture_ns=200,sent_timestamp_ms=66)))
        row=audit(f.d,f.w)['events'][0]
        self.assertEqual(row['latest']['pixels'],'unsampled')
        self.assertFalse(row['both_exact'])

if __name__=='__main__':
    unittest.main()
