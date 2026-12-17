"""Synthetic-only checks across every permitted PICF scene and class."""
import tempfile,unittest
from label_picf import session, export, Path, json, ZipFile
from capture_picf_dataset import CaptureSession, fixture_jpeg, fixture_packet, read_packet, io

class Checks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def fixture(self,n,scene):
        sid='mock-'+scene
        folder=self.root/sid
        cap=CaptureSession(folder,sid,scene,'editor_synthetic')
        packet=read_packet(io.BytesIO(fixture_packet(fixture_jpeg('blue'),version=2,scene=n)).read)
        cap.accept_frame(packet,1,'127.0.0.1')
        cap.stop_reason='selftest_peer_disconnected'
        cap.persist()
        return folder

    def write(self,info,boxes,state='positive',group='same-park'):
        receipt=self.root/'input.json'
        receipt.write_text(json.dumps(dict(names=info['names'],group=group,session=info['session'],
            rows=[dict(sha=info['frames'][0]['sha'],state=state,boxes=boxes)])))
        out=self.root/(info['scene']+state+'.zip')
        export(info,receipt,out)
        return out

    def test_profiles(self):
        count=0
        for n,scene in enumerate(('tree','bugs','statue','room','plant','pet'),1):
            info=session(self.fixture(n,scene),'same-park')
            boxes=[[i,0,0,32,24] for i in range(len(info['names']))]
            count+=len(boxes)
            for state,labels in [('positive',boxes),('negative',[]),('hold',[])]:
                with ZipFile(self.write(info,labels,state)) as z:
                    meta=json.loads(z.read('manifest.json'))
                    self.assertIsNone(meta['split'])
                    self.assertFalse(meta['training_approved'])
                    self.assertNotIn('url',meta['frames'][0])
                    if state=='hold':
                        self.assertEqual(z.namelist(),['manifest.json'])
                        continue
                    key=meta['frames'][0]['label']
                    self.assertTrue(key.startswith('excluded/'+scene+'/same-park/mock-'+scene+'/'))
                    self.assertEqual(z.read(key).decode(),''.join(
                        f'{i} 0.250000000 0.250000000 0.500000000 0.500000000\n' for i in range(len(labels))))
        self.assertEqual(count,12)

    def test_bad_receipts(self):
        info=session(self.fixture(1,'tree'),'same-park')
        b=[0,0,0,64,48]
        for boxes in [[],[b,b],[[1,0,0,10,10]],[[0,0,0,65,48]],[[0,0,0,0,1]],[[False,0,0,64,48]]]:
            with self.assertRaises(ValueError):self.write(info,boxes)
        for state in ('','negative','hold'):
            with self.assertRaises(ValueError):self.write(info,[b],state)
        with self.assertRaises(ValueError):self.write(info,[b],group='other')

    def test_wrong_scene_or_pixels(self):
        for n,scene in [(2,'tree'),(0,'lighter'),(7,'discovery')]:
            with self.assertRaises(ValueError):session(self.fixture(n,scene),'same-park')
        folder=self.fixture(6,'pet')
        (folder/'images/0001.jpg').write_bytes(fixture_jpeg('red'))
        with self.assertRaises(ValueError):session(folder,'same-park')

if __name__=='__main__':unittest.main()
