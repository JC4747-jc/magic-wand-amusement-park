"""Reuse the pinned bounded CUDA diagnostic on newly reviewed, unsplit development images."""
import json,hashlib,runpy
from pathlib import Path
from zipfile import ZipFile
here=Path(__file__).resolve().parent
root=here.parents[1]
assert __debug__ and Path.cwd().resolve()==root
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_bytes().decode('utf-8-sig'))
def build():
    pins={}
    def pinned(name,h):
        p=here.parent/name
        assert sha(p)==h
        pins[p.relative_to(root).as_posix()]=h
        return read(p)
    old=pinned('tree-context-20261221/plan.json','06ff90c19bd3f028d0eacc77672b99ee324883f4802450b1f68a950334c5d087')
    replay=pinned('tree-replay-20261221/plan.json','7791e0a80c8632fa37b8e09036606066717d3a8afde1f78cd5724dd7085e2114')
    positive=pinned('tree-coverage-20261221/plan.json','184c59647560603a76ead35b2e3ed34431508b8b0bae98e08e0b0de204fec782')
    binding=pinned('tree-saplings-20261221/binding.json','24fb1d1ecf74c1006842f32096bed22398261fbe5f9c761f7c7895522dc907e3')
    assert old['models'][0]==replay['models'][1]
    models=old['models']+replay['models'][:1]+positive['models']
    assert len({v['sha256'] for v in models})==7
    archive=here.parent/'tree-saplings-20261221/labels.zip'
    pins[archive.relative_to(root).as_posix()]=binding['labels']
    assert sha(archive)==binding['labels'] and not binding['training_approved']
    rows=[]
    with ZipFile(archive) as z:
        for r in binding['records']:
            if r['status']=='hold':
                assert 'member' not in r
                continue
            assert r['status']=='pending-review' and r['split'] is None
            raw=z.read(r['member'])
            assert hashlib.sha256(raw).hexdigest()==r['label']
            c,x,y,a,b=map(float,raw.split())
            w,h=r['size']
            box=[round((x-a/2)*w),round((y-b/2)*h),round((x+a/2)*w),round((y+b/2)*h)]
            assert c==0 and r['gt']==[['Tree',box]]
            path='.codex-tmp/yolo-training/tree-saplings-20261221/'+str(r['source']['id'])+'.jpg'
            assert sha(root/path)==r['sha256']
            rows.append(dict(image_id=r['key'],source_path=path,sha256=r['sha256'],size=r['size'],
                        role='previously_observed_diagnostic',split='saplings',target=box))
        assert len(z.namelist())==len(rows)==4
    return dict(mode='INFERENCE_ONLY',deployment_approved=False,models=models,diagnostic_images=rows,
                protected_inputs=pins,limitations=['Draft labels. Not blind, stereo, device or production acceptance.'])

def scripts():
    prior=here.parent/'tree-coverage-20261221/prepare.py'
    assert sha(prior)=='c083b409958ad2a02341496c98cd5bf67d68f95cfc6d353c3bd9cda5cbaf70bd'
    scripts=runpy.run_path(str(prior))['scripts']()
    runner=scripts['tree_positive.py'].replace('tree-coverage-20261221',here.name).replace('rows[88:106]','rows')
    assert '[(640,t) for t in rows]+[(960,t) for t in rows]' in runner
    return {'tree_sapling_check.py':runner,'tree_sapling_check_bounded.ps1':scripts['tree_positive_bounded.ps1'].replace('tree_positive.py','tree_sapling_check.py')}

if __name__=='__main__':
    (here/'plan.json').write_bytes(json.dumps(build(),indent=2).encode())
    for name,text in scripts().items():
        p=root/'Tools'/name
        if not p.exists():p.write_bytes(text.encode())
        assert p.read_bytes()==text.encode()
