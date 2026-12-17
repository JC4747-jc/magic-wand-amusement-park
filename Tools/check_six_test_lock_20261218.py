"""Read-only regression probes; each mutation exists in memory only."""
from lock_six_test_20261218 import BASE, LOCK, PIN, ZipFile, check, freeze, sha, json, hashlib

class Overlay:
    def __init__(self,src,mode):
        self.src=src
        self.namelist=src.namelist
        idx=json.loads(src.read('index.json'))
        rows=idx['records']
        a=next(r for r in rows if r['split']=='test')
        b=next(r for r in rows if r['split']=='train')
        rows.remove(a); rows.remove(b)
        rows[:0]=[a,b]
        self.changes={}
        if mode in ('image','label'):
            self.changes[a[mode]]=src.read(a[mode])+b' '
        elif mode=='group':
            b['source_group']=a['source_group']
        elif mode=='flip':
            import io
            from PIL import Image, ImageOps
            img=Image.open(io.BytesIO(src.read(a['image'])))
            output=io.BytesIO()
            ImageOps.mirror(img).save(output,format='PNG')
            self.changes[b['image']]=output.getvalue()
            b['image_sha256']=sha(output.getvalue())
        elif mode=='missing':
            rows.pop(0)
        elif mode=='source':
            a['batch']='tree-isolation'
        elif mode=='relocate':
            a['split']='valid'
        else:
            raise ValueError(mode)
        self.changes['index.json']=json.dumps(idx).encode()

    def read(self,p):
        return self.changes[p] if p in self.changes else self.src.read(p)

if __name__=='__main__':
    with BASE.open('rb') as f:
        check(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'base')
    with ZipFile(BASE) as z:
        data,hits=freeze(z)
        check(not hits and LOCK.read_bytes()==data and sha(data)=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','baseline')
        print('baseline',sha(data))
        for mode in ('image','label','group','flip','missing','source','relocate'):
            probe=Overlay(z,mode)
            try:
                freeze(probe)
            except ValueError as exc:
                print(mode,'rejected',exc)
            else:
                raise ValueError('mutation accepted: '+mode)

