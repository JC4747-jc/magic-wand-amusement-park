"""Bind the development Tree fit to the reviewed negative set, never open test media."""
import json
from windows_statue_training_policy import ROOT, digest
from train_six_transfer import prepare_716
from six_history import conflicts

reports = ROOT/'Reports'
manifest = reports/'tree-contrast-20261221/manifest.json'


def prepare_contrast(profile, create=False):
    assert __debug__ and profile == 'tree'
    base, names, info = prepare_716(profile)
    root = base.parents[2]/'tree-negatives-6466bb7c12f7'
    assert root.resolve() == root and names == ['Tree']
    pins = {}

    def read(path, pin):
        file = reports/path
        assert digest(file) == pin, path
        pins[path] = pin
        return json.loads(file.read_bytes())

    prior = read('six-ready-20261219/manifest.json', info['dev_sha256'])
    credits = read('six-history-20261219/credits.json', prior['pins']['credits'])
    assert not conflicts(credits)
    sources = {r['key']:r for r in credits}
    records = {r['key']:r for r in prior['records']}
    review = read('tree-negatives-20261221/review.json','6466bb7c12f7f88146cd040eef8bd724e20f02bcbd021e255320ae92f3308232')
    added = [r for r in review['records'] if r['decision']=='negative_candidate']
    protected = []
    for folder, pin in [
        ('six-blind-queue-20261218','ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b'),
        ('field-groups-20261219','ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda'),
        ('sofa-field-20261219','263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad')]:
        protected.extend(read(folder+'/queue.json',pin)['mapping'])
    assert len(protected)==len({p['hash'] for p in protected})==110
    assert len(added)==len({r['group'] for r in added})==16
    files, attribution = {}, []
    for r in added:
        k, h = r['key'], r['image']
        c, row = sources[k], records[k]
        assert k.split('/')[0] in ('plant','room','statue')
        assert c['side']==row['side']=='train' and c['group']==row['group']==r['group']
        assert h==c['image']==prior['files'][row['path']]
        assert all(k!=p['key'] and p['hash'] not in (h,c['original']) for p in protected)
        assert all(t['image']!=h for t in credits if t['key'].startswith('tree/'))
        files['images/'+h+'.jpg']=h
        files['labels/'+h+'.txt']='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
        attribution.append({f:c.get(f) for f in ('key','image','original','previous','reason','group','page','title','author','institution','license','credit','method')})
    folder=root/'train'
    assert len(files)==32 and files=={p.relative_to(folder).as_posix():digest(p) for p in folder.rglob('*') if p.is_file()}
    data=root/'data.yaml'
    train=[(p/'train/images').as_posix() for p in (base.parent,root)]
    yaml=('train: '+json.dumps(train)+'\nval: '+(base.parent/'valid/images').as_posix()+'\nnames: ["Tree"]\n').encode()
    stats=info['profiles'][profile]
    stats['train'].update(images=stats['train']['images']+16,empty=stats['train']['empty']+16)
    if create and not data.exists():
        data.write_bytes(yaml)
    assert data.read_bytes()==yaml
    evidence=dict(source='ef8a68ffefa2ef1420b67ee20e1b68d96e7336d2',pins=pins,added=attribution,
                  protected_metadata_only=len(protected),files=files,yaml=digest(data),stats=stats,approved=False)
    if create and not manifest.exists():
        manifest.write_bytes(json.dumps(evidence,ensure_ascii=False,indent=2).encode())
    assert json.loads(manifest.read_bytes())==evidence
    return data,names,dict(dev_sha256=digest(manifest),profiles={profile:stats})


if __name__=='__main__':
    print(prepare_contrast('tree',create=True))

