"""Prepare the fixed replay and derive local launchers without changing historical runners."""
import hashlib,json
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
assert Path.cwd()==here.parents[1]

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def read(p,h):
    assert sha(p)==h,p
    return json.loads(Path(p).read_bytes())

def build():
    plans=[read('Reports/'+p,h) for p,h in [
        ('tree-context-20261221/plan.json','06ff90c19bd3f028d0eacc77672b99ee324883f4802450b1f68a950334c5d087'),
        ('tree-miti-distance-20261221/plan.json','0e6cacd8ba1206ae406554e1e994a25ee7000da0dbb664fc6c533e3779be5a74'),
        ('tree-miti-scale-20261221/confirm.json','0c1394346089c571db545ad5cfc9f6e5abcab9632fa796d428d702713285b95c')]]
    plan=plans[0]
    rows=plan['diagnostic_images']
    pins=plan['protected_inputs']
    folder='Reports/tree-contrast-20261221/'
    pins[folder+'fit.json']='14dc43fc056b30b2d8ae78a9d17f7f3a624451a77d4d78888bf7babc20f88c9b'
    fit=read(folder+'fit.json',pins[folder+'fit.json'])
    pins[folder+'manifest.json']=fit['dev']
    new=read(folder+'manifest.json',fit['dev'])
    old=plan['models'][0]
    assert old['name']=='candidate'
    plan['models']=[dict(name='contrast',path='.codex-tmp/yolo-training/artifacts/'+fit['run_id']+'/best.pt',sha256=fit['best']),old]
    plan['limitations']=['Development only. Baseline rerun only on eight Tree validation images. No stereo or gesture acceptance.']
    base=Path(rows[0]['source_path']).parents[3]
    for p,split in zip(plans[1:],['pilot','confirm']):
        pins.update(p['protected_inputs'])
        for r in p['diagnostic_images']:
            r.update(split=split,image_id=split+'/'+r['image_id'])
            rows.append(r)
    manifest='Reports/six-ready-20261219/manifest.json'
    files=read(manifest,pins[manifest])['files']
    for k,h in sorted(files.items()):
        if not k.startswith('tree/valid/images/'):continue
        path=base/k
        label=Path(k.replace('/images/','/labels/')).with_suffix('.txt')
        assert sha(path)==h and sha(base/label)==files[label.as_posix()]
        pins[(base/label).as_posix()]=files[label.as_posix()]
        with Image.open(path) as im:w,height=im.size
        boxes=[]
        for line in (base/label).read_text().splitlines():
            c,x,y,a,b=map(float,line.split())
            assert c==0
            boxes.append(dict(xyxy_pixels=[(x-a/2)*w,(y-b/2)*height,(x+a/2)*w,(y+b/2)*height]))
        rows.append(dict(image_id='tree/'+path.stem,source_path=path.as_posix(),sha256=h,size=[w,height],
                         split='tree',role='previously_observed_diagnostic',boxes=boxes))
    hashes={r['sha256'] for r in rows}
    assert len(hashes)==len(rows)==114 and len({r['image_id'] for r in rows})==114
    assert hashes.isdisjoint({r['image'] for r in new['added']}|{v for k,v in files.items() if '/train/images/' in k})
    return plan

def launchers():
    runner=Path('Tools/tree_context.py')
    launcher=Path('Tools/tree_context_bounded.ps1')
    assert sha(runner)=='f96fca56bcd79c22a4572a18be24425796a9499adfdd89011a2b88dca245375e'
    assert sha(launcher)=='8181d41335e43b9e3ecb34cd5ddb46d1459866ee2faaed370085daff69b541d5'
    s=runner.read_text().replace('tree-context-20261221','tree-replay-20261221')
    s=s[:s.index('    global PLAN')]+s[s.index('    admitted ='):]
    s=s[:s.index('    assert (len(rows)')]+"""    from runpy import run_path
    assert plan==run_path(str(PLAN.with_name('prepare.py')))['build']()
"""+s[s.index('    for row in rows:'):]
    s=s.replace("('training_context' if mining else 'previously_observed_diagnostic')","'previously_observed_diagnostic'")
    s=s.replace('            for row in rows:\n                guard.check','            for row in (rows if spec["name"]=="contrast" else rows[-8:]):\n                guard.check')
    return {'tree_replay.py':s,'tree_replay_bounded.ps1':launcher.read_text().replace('tree_context.py','tree_replay.py')}

if __name__=='__main__':
    plan=build()
    (here/'plan.json').write_bytes(json.dumps(plan,indent=2).encode())
    for name,source in launchers().items():
        path=Path('Tools')/name
        if path.exists():assert path.read_bytes()==source.encode()
        else:path.write_bytes(source.encode())
