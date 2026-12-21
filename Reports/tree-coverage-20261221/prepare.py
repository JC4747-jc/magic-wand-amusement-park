from pathlib import Path
import json,hashlib,runpy
here=Path(__file__).resolve().parent
prior=here.parent/'tree-replay-20261221'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(prior/'prepare.py')=='6c952892a71acf242038dfdbd08ef03ebbc593e95b09c6a2c97a3cb9e81a49c7'
old=runpy.run_path(str(prior/'prepare.py'))

def build():
    plan=old['build']()
    assert plan==json.loads((prior/'plan.json').read_bytes())
    assert sha(here/'fit.json')=='04c7ac7ec33f82bdfcf9da16858cffa8d072b3eec642d5416891c57679d647c3'
    fit=json.loads((here/'fit.json').read_bytes())
    plan['models']=[dict(name='coverage',path='.codex-tmp/yolo-training/artifacts/'+fit['run_id']+'/best.pt',sha256=fit['best'])]
    for p in ['fit.json','manifest.json']:
        plan['protected_inputs']['Reports/tree-coverage-20261221/'+p]=sha(here/p)
    assert sha(here/'manifest.json')==fit['dev']
    plan['limitations']=['Development replay only. 114 at 640 plus 18 previously observed Miti360 at 960.']
    return plan

def scripts():
    s=old['launchers']()
    runner=s['tree_replay.py'].replace('tree-replay-20261221','tree-coverage-20261221')
    runner=runner.replace('for row in (rows if spec["name"]=="contrast" else rows[-8:]):','for size,row in [(640,t) for t in rows]+[(960,t) for t in rows[88:106]]:')
    runner=runner.replace('imgsz=640','imgsz=size').replace("'image_id':row","'imgsz':size,'image_id':row").replace("setdefault(row['split'],","setdefault(str(size)+'/'+row['split'],")
    return {'tree_positive.py':runner,'tree_positive_bounded.ps1':s['tree_replay_bounded.ps1'].replace('tree_replay.py','tree_positive.py')}

if __name__=='__main__':
    (here/'plan.json').write_bytes(json.dumps(build(),indent=2).encode())
    for name,text in scripts().items():
        p=Path('Tools')/name
        if not p.exists():p.write_bytes(text.encode())
        assert p.read_bytes()==text.encode()
