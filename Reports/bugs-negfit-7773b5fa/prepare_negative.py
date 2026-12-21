from pathlib import Path
from hashlib import sha256
import json
ROOT=Path.cwd()
dest=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/bugs-negfit-7773b5fa')
def digest(p):return sha256(p.read_bytes()).hexdigest()
def save(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        with p.open('xb') as f:f.write(b)
def prepare():
    assert __debug__
    src=Path('Reports/bugs-positive-fit-20261221/candidate.json')
    assert digest(src)=='99294441554020dda5d38cd22cfb20ff231a451544ca5e685526c8f5d4b0ea75'
    data=json.loads(src.read_bytes())
    old=dest.parent/data['folder']
    for k,h in data['hashes'].items():assert digest(old/k)==h
    neg=ROOT/'.codex-tmp/yolo-training/bugs-negative-7773b5fa/negative'
    assert digest(neg/'negative.json')==digest(Path('Reports/bugs-negative-7773b5fa/negative.json'))=='d77f8cdb8061346f03760e1a6e0377058da510e282ba3eaec6250022fb659577'
    blocked=json.loads(Path('Reports/bugs-scale-7773b5fa/scores.json').read_bytes())['inputs']
    excepted={v['hash'] for v in blocked.values()}
    extra=[]
    for item in json.loads((neg/'negative.json').read_bytes())['records']:
        name=item['key'].replace('/','-')
        img=neg/'images'/(name+'.jpg')
        label=neg/'labels'/(name+'.txt')
        assert digest(img)==item['sha256'] and not label.read_bytes() and not item['targets']
        extra.append(str(img))
        data['records'].append(['bugs/'+name,'train',digest(img),digest(label)])
    train=(old/'train.txt').read_text().splitlines()+extra
    valid=(old/'valid.txt').read_text().splitlines()
    assert len(set(train))==len(train)==261 and len(valid)==16
    assert len({r[2] for r in data['records']})==277
    assert not excepted.intersection(r[2] for r in data['records'] if r[1]=='train')
    for side,paths in [('train',train),('valid',valid)]:
        expected={r[0]:r[2:] for r in data['records'] if r[1]==side}
        for path in map(Path,paths):
            assert expected.pop('bugs/'+path.stem)==[digest(path),digest(path.parent.parent/'labels'/(path.stem+'.txt'))]
        assert not expected
    dest.mkdir(exist_ok=True)
    save(dest/'train.txt', ('\n'.join(train)+'\n').encode())
    save(dest/'valid.txt',(old/'valid.txt').read_bytes())
    save(dest/'bugs.yaml',json.dumps(dict(json.loads((old/'bugs.yaml').read_bytes()),path=dest.as_posix())).encode())
    data['hashes']={k:digest(dest/k) for k in data['hashes']}
    data['count']['train']=261
    data['folder']=dest.name
    return dest/'bugs.yaml',data

if __name__=='__main__':
    _,d=prepare()
    print(d['count'],d['boxes'])
    w=Path('.codex-tmp/fit-positive-20261221.py')
    ps=w.with_suffix('.ps1')
    assert digest(w)=='305f1a6ce6234218d512d599d43edaf1517405f7ddcfa5150c746b5bac336a1a'
    assert digest(ps)=='d91f056f6e8bbe0871340ffcac7f41d6e01dd07411f3e8813336dc3138cbbff2'
    code=w.read_text()
    code=code[:code.index('from positive_fit')]+"sys.path.insert(0,'Reports/bugs-negfit-7773b5fa')\nfrom prepare_negative import prepare as prepare_lists\n"+code[code.index('from windows_statue'):]
    code=code[:code.index('def prepare_lists():')]+code[code.index('def main():'):]
    code=code.replace('Tools/positive_fit.py','Reports/bugs-negfit-7773b5fa/prepare_negative.py')
    launch=ps.read_text(encoding='utf-8-sig').replace('fit-positive-20261221.py','fit-negfit-7773b5fa.py')
    for ext,text in [('py',code),('ps1',launch)]:
        text=text.replace('bugs-positive','bugs-negfit').replace('bugs-win-positive','bugs-win-negfit')
        save(w.with_name('fit-negfit-7773b5fa.'+ext),text.encode())
