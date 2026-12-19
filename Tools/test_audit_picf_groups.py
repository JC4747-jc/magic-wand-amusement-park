"""Temporary synthetic sessions. PICF_DEV725 enables the local development-image test."""
import io,json,os,tempfile,unittest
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
        with Image.open(io.BytesIO(jpeg)) as pic:
            cap.accept_frame((1,1,*pic.size,jpeg,'room'),1,'127.0.0.1')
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

    def test_single_development_source(self):
        with self.assertRaisesRegex(ValueError,'choose one'):
            run([],self.root,self.root)
        with self.assertRaises(FileNotFoundError):
            run([],dev725=self.root)

    @unittest.skipUnless(os.environ.get('PICF_DEV725'),'local development trees required')
    def test_development_capture_collision(self):
        root=Path(os.environ['PICF_DEV725'])
        name='commons-104812612'
        jpg=(root/'indoor-extra-61b8e9fa31b6/room/images'/(name+'.jpg')).read_bytes()
        with Image.open(io.BytesIO(jpg)) as im:
            buf=io.BytesIO()
            ImageOps.mirror(im).save(buf,'JPEG',quality=90)
        a=self.fixture('copy-room','site-a',jpg)
        b=self.fixture('mirror-room','site-b',buf.getvalue())
        report=run([a,b],dev725=root)
        self.assertEqual(report['images'],727)
        self.assertEqual(report['comparisons']['train/valid'],629*96)
        self.assertEqual(report['comparisons']['train/unassigned'],629*2)
        self.assertEqual(report['comparisons']['unassigned/valid'],96*2)
        for session_id,kind in [('copy-room','identical_bytes'),('mirror-room','near_mirror')]:
            hits=[p['b'] for p in report['review_pairs'] if p['a'].startswith(session_id+'/')
                  and p['kind']==kind and p['pair']=='train/unassigned']
            self.assertCountEqual(hits,['room/'+name,'plant/'+name])
        self.assertFalse(report['split_assigned'] or report['training_approved'] or report['device_verified'])

    @unittest.skipUnless(os.environ.get('PICF_DEV794'),'expanded data and local supplement required')
    def test_expanded_collision(self):
        root=Path(os.environ['PICF_DEV794'])
        with self.assertRaisesRegex(ValueError,'choose one'):
            run([],dev725=root,dev794=root)
        from picf_inventory import cache
        photo=root/'chair-extra-r1/images/commons-102126742.jpg'
        a=self.fixture('chair-copy','site-a',photo.read_bytes())
        with Image.open(cache/'edge-chair-20261219/cfbec9a293d2ee73.jpg') as im:
            buf=io.BytesIO()
            ImageOps.mirror(im).save(buf,'JPEG',quality=90)
        b=self.fixture('chair-flip','site-b',buf.getvalue())
        doc=run([a,b],dev794=root)
        self.assertEqual(doc['coverage']['unique'],dict(train=631,valid=96,supplement=63))
        self.assertEqual(doc['comparisons']['supplement/unassigned'],126)
        self.assertEqual(doc['comparisons']['train/valid'],635*96)
        hits={(p['a'].split('/')[0],p['b'],p['kind']) for p in doc['review_pairs'] if 'unassigned' in p['pair']}
        self.assertIn(('chair-copy','room/commons-102126742','identical_bytes'),hits)
        self.assertIn(('chair-flip','room/oi-cfbec9a293d2ee73','near_mirror'),hits)
        self.assertFalse(any(doc[k] for k in ('training_approved','device_verified','split_assigned','test_pixels_used')))

    @unittest.skipUnless(os.environ.get('PICF_DEV828'),'four insect batches required')
    def test_bug_candidates(self):
        root=Path(os.environ['PICF_DEV828'])
        with self.assertRaisesRegex(ValueError,'choose one'):
            run([],dev794=root,dev828=root)
        from picf_bug_candidates import out,collect
        from picf_inventory import cache,sha
        manifest,blob=collect()
        self.assertEqual(blob,(out/'bugs34.zip').read_bytes())
        self.assertEqual(manifest['held_same_group'],{'inat-observer-1361567':['inat-photo-224690710']})
        self.assertCountEqual(manifest['groups']['inat-observer-1361567'],
                              ['inat-photo-224689794','inat-photo-224690721','inat-photo-224690670'])
        with ZipFile(io.BytesIO(blob)) as z:
            self.assertEqual(len(z.namelist()),35)
            self.assertEqual(json.loads(z.read('manifest.json')),manifest)
            for r in manifest['records']:
                label=z.read(r['member'])
                self.assertEqual(sha(label),r['label'])
                self.assertEqual(len(label.splitlines()),len(r['classes']))
        photo=cache/'bugs-roach-groups-20261219/frames/inat-photo-694796954.jpg'
        a=self.fixture('copy-bug','site-a',photo.read_bytes())
        with Image.open(photo) as im:
            buf=io.BytesIO()
            ImageOps.mirror(im).save(buf,'JPEG',quality=90)
        b=self.fixture('mirror-bug','site-b',buf.getvalue())
        doc=run([a,b],dev828=root)
        self.assertEqual(doc['inputs']['bugs34'],sha(blob))
        self.assertEqual(doc['comparisons']['bugs34/unassigned'],68)
        self.assertEqual(doc['images'],830)
        self.assertEqual(doc['coverage']['unique']['bugs34'],34)
        hits={(p['a'].split('/')[0],p['kind']) for p in doc['review_pairs']
              if p['b']=='bugs/inat-photo-694796954'}
        self.assertEqual(hits,{('copy-bug','identical_bytes'),('mirror-bug','near_mirror')})
        self.assertFalse(any(doc[k] for k in ('training_approved','device_verified','split_assigned','test_pixels_used')))

    @unittest.skipUnless(os.environ.get('PICF_DEV786'),'combined profile paths required')
    def test_combined(self):
        from six786 import build,out
        from picf_inventory import cache
        from hashlib import sha256
        root=Path(os.environ['PICF_DEV786'])
        doc,lists=build(root)
        m=json.loads((out/'manifest.json').read_bytes())
        self.assertEqual({k:m[k] for k in doc},doc)
        folder=root/m['folder']
        self.assertEqual(len(m['hashes']),18)
        for n,h in m['hashes'].items():
            data=(folder/n).read_bytes()
            self.assertEqual(sha256(data).hexdigest(),h)
            if n.endswith('.txt'):
                self.assertEqual(data.decode().splitlines(),lists[n])
            else:
                self.assertEqual(Path(json.loads(data)['path']),(folder/n).parent)
        with self.assertRaisesRegex(ValueError,'choose one'):
            run([],dev786=root,dev828=root)
        a=self.fixture('active-copy','site-a',(cache/'statue-garden-20261219/35617038.jpg').read_bytes())
        b=self.fixture('removed-copy','site-b',(root/m['excluded']['path']).read_bytes())
        c=self.fixture('held-copy','site-c',(cache/'statue-garden-20261219/8346330.jpg').read_bytes())
        buf=io.BytesIO()
        with Image.open(cache/'tree-meadow-20261219/149404698.jpg') as im:
            ImageOps.mirror(im).save(buf,'JPEG',quality=90)
        d=self.fixture('tree-flip','site-d',buf.getvalue())
        report=run([a,b,c,d],dev786=root)
        hits={(p['a'].split('/')[0],p['b'],p['kind']) for p in report['review_pairs'] if 'unassigned' in p['pair']}
        self.assertIn(('active-copy','statue/commons-35617038','identical_bytes'),hits)
        self.assertIn(('removed-copy',m['excluded']['key'],'identical_bytes'),hits)
        self.assertIn(('held-copy','held/commons-8346330','identical_bytes'),hits)
        self.assertIn(('tree-flip','tree/commons-149404698','near_mirror'),hits)
        self.assertEqual(report['images'],874)
        self.assertFalse(report['training_approved'] or report['device_verified'])

    @unittest.skipUnless(os.environ.get('PICF_DEV786'),'combined profile paths required')
    def test_legacy45(self):
        from legacy45 import out,root,sha,verify,read
        with self.assertRaisesRegex(ValueError,'requires dev786'):
            run([],legacy45=True)
        inputs={}
        rows=read(inputs)
        index=json.loads((out/'index.json').read_bytes())
        self.assertEqual(index['inputs'],inputs)
        self.assertEqual(set(rows),set(index['rows']))
        boxes=0
        for key,r in index['rows'].items():
            draft=r.pop('proposal',None)
            self.assertEqual(rows[key],r)
            if draft:
                profile=r['source']['profile']
                label=(out/'drafts'/profile/(key+'.txt')).read_bytes()
                self.assertEqual(sha(label),draft['label'])
                verify(label,dict(profile=profile,size=r['size'],gt=draft['gt']))
                boxes+=len(draft['gt'])
        self.assertEqual(boxes,4)
        key='commons-70751657'
        raw=(root/rows[key]['local']).read_bytes()
        buf=io.BytesIO()
        with Image.open(io.BytesIO(raw)) as im:
            ImageOps.mirror(im).save(buf,'JPEG',quality=90)
        a=self.fixture('loft-copy','site-a',raw)
        b=self.fixture('loft-flip','site-b',buf.getvalue())
        doc=run([a,b],dev786=Path(os.environ['PICF_DEV786']),legacy45=True)
        self.assertEqual(doc['images'],917)
        self.assertEqual(sum(doc['comparisons'].values()),917*916//2)
        hits={(p['a'].split('/')[0],p['kind']) for p in doc['review_pairs'] if p['b']=='legacy/'+key}
        self.assertEqual(hits,{('loft-copy','identical_bytes'),('loft-flip','near_mirror')})
        self.assertFalse(doc['training_approved'] or doc['device_verified'] or doc['test_pixels_used'])

    @unittest.skipUnless(os.environ.get('PICF_DEV802'),'combined profile paths required')
    def test_extended(self):
        from six802 import cache,out,sha,canonical
        root=Path(os.environ['PICF_DEV802'])
        with self.assertRaisesRegex(ValueError,'choose one'):
            run([],dev802=root,dev786=root)
        a=self.fixture('bed-copy','site-a',(cache/'indoor-mix-20261219/74088171.jpg').read_bytes())
        b=self.fixture('vessel-copy','site-b',(cache/'bronze-animals-20261219/35142238.jpg').read_bytes())
        doc=run([a,b],dev802=root)
        self.assertEqual(doc['images'],941)
        self.assertEqual(sum(doc['comparisons'].values()),941*940//2)
        manifest=json.loads((out/'manifest.json').read_bytes())
        self.assertEqual(doc['inputs']['active_records'],sha(canonical(manifest['records'])))
        new={(p['b'],p['pair']) for p in doc['review_pairs']
             if 'unassigned' in p['pair'] and p['kind']=='identical_bytes'}
        self.assertEqual(new,{('room/commons-74088171','train/unassigned'),
                              ('statue/commons-35142238','held/unassigned')})
        old=json.loads((out.parent/'legacy45-20261219/scan.json').read_bytes())
        self.assertEqual([p for p in doc['review_pairs'] if 'unassigned' not in p['pair']],old['review_pairs'])
        self.assertFalse(doc['training_approved'] or doc['device_verified'] or doc['test_pixels_used'])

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
