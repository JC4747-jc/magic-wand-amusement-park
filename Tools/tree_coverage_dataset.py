"""Materialize hash-bound launchers for a positive-only increment."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from train_six_transfer import prepare_716
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def prepare_coverage(profile):
    assert profile=='tree' and __debug__
    base,names,meta=prepare_716(profile)
    file=ROOT/'Reports/tree-coverage-20261221/manifest.json'
    pin='0518d0003b5511af4d625fa6bb678ca3a623c2e777573d1a1a01d62dded840b1'
    assert digest(file)==pin
    m=json.loads(file.read_bytes())
    assert m['pins']['six-ready-20261219/manifest.json']==meta['dev_sha256']
    folder=base.parents[2]/('tree-coverage-'+pin[:12])
    assert folder.resolve()==folder
    expected={'data.yaml':'0025b52ffd3368214e60e2de2f33c064aa99ee140a3126cbb54cb7656ee075b5'}
    for r in m['train'][51:]:
        stem=r['key'].split('-')[-1]
        expected['train/images/'+stem+'.jpg']=r['image']
        expected['train/labels/'+stem+'.txt']=r['label']
    assert len(expected)==33 and expected=={p.relative_to(folder).as_posix():digest(p) for p in folder.rglob('*') if p.is_file()}
    stats=dict(train=dict(images=67,empty=13,classes={'Tree':56}),valid=m['valid'])
    return folder/'data.yaml',names,dict(dev_sha256=pin,profiles={'tree':stats})

def scripts():
    result={}
    for name,pin in [('train_tree_contrast.py','4f52eb5cb298e81cb9ae7f76046824d19a79fe7342d7f74e6188fa18c9d90731'),
                     ('train_tree_contrast_bounded.ps1','41331de10360293e87f7c7db77405319a78458c33b04fed3d4e51e4d1a9cbfe1')]:
        p=ROOT/'Tools'/name
        assert digest(p)==pin
        result[name.replace('contrast','coverage')]=p.read_bytes().replace(b'contrast',b'coverage')
    return result

if __name__=='__main__':
    prepare_coverage('tree')
    for name,data in scripts().items():
        p=ROOT/'Tools'/name
        if not p.exists():p.write_bytes(data)
        assert p.read_bytes()==data
