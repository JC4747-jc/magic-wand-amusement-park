"""In-memory patterns and temporary synthetic sessions only."""
import io,json,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageOps
from capture_picf_dataset import CaptureSession
from label_picf import session,export
from audit_picf_groups import run,match,fingerprint

def pattern(quality=95,mirror=False):
    im=Image.new('RGB',(160,120))
    im.putdata([((x*2)%256,(x+y)%256,(y*3)%256) for y in range(120) for x in range(160)])
    out=io.BytesIO()
    (ImageOps.mirror(im) if mirror else im).save(out,'JPEG',quality=quality)
    return out.getvalue()

class Checks(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)

    def fixture(self,name,group,jpeg):
        folder=self.root/name
        cap=CaptureSession(folder,name,'room','editor_synthetic')
        cap.accept_frame((1,1,160,120,jpeg,'room'),1,'127.0.0.1')
        cap.stop_reason='selftest_peer_disconnected'
        cap.persist()
        info=session(folder,group)
        receipt=folder/'labels.json'
        receipt.write_text(json.dumps(dict(session=info['session'],group=group,names=info['names'],
            rows=[dict(sha=info['frames'][0]['sha'],state='positive',boxes=[[0,1,2,110,112]])])))
        archive=folder/'review.zip'
        export(info,receipt,archive)
        return folder,group,receipt,archive

    def test_same_site_and_changed_group(self):
        a=self.fixture('take-a','same-site',pattern())
        b=self.fixture('take-b','same-site',pattern(80))
        c=self.fixture('take-c','other-site',pattern())
        report=run([a,b,c])
        self.assertEqual(len(report['groups']['same-site']),2)
        self.assertFalse(report['split_assigned'])
        self.assertEqual([r['kind'] for r in report['review_pairs']],
                         ['near_normal','identical_bytes','near_normal'])
        self.assertFalse(report['review_pairs'][1]['same_group'])
        with self.assertRaises(ValueError):run([a,a])

    def test_metadata_and_mirror(self):
        data=pattern()
        fp=lambda b:fingerprint(b,'test','site','unassigned')
        self.assertEqual(match(fp(data),fp(data+b'padding')),'identical_pixels')
        self.assertEqual(match(fp(data),fp(pattern(90,True))),'near_mirror')

    def test_tamper(self):
        for case in ['jpeg','receipt','txt','manifest','extra']:
            item=self.fixture('take-'+case,'room-test',pattern())
            folder,group,receipt,archive=item
            if case=='jpeg':
                (folder/'images/0001.jpg').write_bytes(pattern(90))
            elif case=='receipt':
                receipt.write_bytes(receipt.read_bytes()+b' ')
            else:
                with ZipFile(archive) as z:
                    members={k:z.read(k) for k in z.namelist()}
                if case=='extra':members['extra']=b''
                else:
                    key=next(k for k in members if case in k)
                    members[key]+=b' '
                with ZipFile(archive,'w') as z:
                    for k,v in members.items():z.writestr(k,v)
            with self.assertRaises(ValueError):run([item])

if __name__=='__main__':unittest.main()
