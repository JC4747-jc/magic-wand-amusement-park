from pathlib import Path
import json,hashlib
from PIL import Image

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def build():
    root=Path('Reports')
    data=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4')
    mp=root/'six-ready-20261219/manifest.json'
    assert digest(mp)=='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
    m=json.loads(mp.read_bytes())
    prior=root/'tree-context-20261221/plan.json'
    assert digest(prior)=='06ff90c19bd3f028d0eacc77672b99ee324883f4802450b1f68a950334c5d087'
    models=json.loads(prior.read_bytes())['models'][:2]
    assert [u['name'] for u in models]==['candidate','confusers']
    for u in models:assert digest(Path(u['path']))==u['sha256']
    rows=[]
    excluded=[x for x in m['records'] if x['side']!='train' or x['key'].startswith('tree/')]
    seen={m['files'][x['path']] for x in excluded}
    groups={x['group'] for x in excluded}
    for u in m['records']:
        scene=u['key'].split('/')[0]
        if scene not in ('room','plant','statue') or u['side']!='train':continue
        p=data/u['path']
        image=m['files'][u['path']]
        if image in seen or u['group'] in groups:continue
        assert p.resolve().is_relative_to((data/scene/'train/images').resolve())
        assert image==digest(p)
        with Image.open(p) as im:size=list(im.size)
        rows.append(dict(image_id=u['key'],source_path=p.as_posix(),sha256=image,size=size,role='training_context',split=scene))
        seen.add(image)
    assert len(rows)==245
    return dict(mode='INFERENCE_ONLY',deployment_approved=False,models=models,diagnostic_images=rows,
                protected_inputs={p.as_posix():digest(p) for p in [mp,prior]},
                limitations=['Train-side hard negative mining only. Not accuracy, not exhaustive Tree annotations.'])

if __name__=='__main__':
    Path(__file__).with_name('plan.json').write_text(json.dumps(build(),indent=2)+'\n')