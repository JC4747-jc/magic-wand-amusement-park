"""Paired development training with frozen validation membership and pinned Windows guard."""
from pathlib import Path
from hashlib import sha256
import json

pins={'room-base96':('six786-20261219','916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946'),
      'room-plus104':('six802-20261219','7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588')}

def prepare_room(experiment):
    from six802 import target,pinned,require,CLASSES
    from field_coverage import decode
    from collections import Counter
    root=target.parent
    docs={k:json.loads(pinned(Path('Reports')/n/'manifest.json',h)) for k,(n,h) in pins.items()}
    m=docs[experiment]
    folder=root/m['folder']/'room'
    require(docs['room-plus104']['records'][:786]==docs['room-base96']['records'],'original records')
    require(len({d['hashes']['room/valid.txt'] for d in docs.values()})==1,'validation changed')
    config=folder/'data.yaml'
    data=json.loads(pinned(config,m['hashes']['room/data.yaml']))
    require(data==dict(path=folder.as_posix(),names=CLASSES['room'],train='train.txt',val='valid.txt'),'config')
    for side,n in [('train',96 if experiment=='room-base96' else 104),('valid',25)]:
        keys=[r for r in m['records'] if r['side']==side and r['key'].startswith('room/')]
        paths=pinned(folder/(side+'.txt'),m['hashes']['room/'+side+'.txt']).decode().splitlines()
        require(paths==[str(root/r['path']) for r in keys] and len(set(paths))==n,side)
        counts=Counter()
        for r in keys:
            im=root/r['path']
            lab=im.parent.parent/'labels'/(im.stem+'.txt')
            require(im.resolve()==im and lab.resolve()==lab and im.is_relative_to(root),im)
            pinned(im,r['image'])
            counts.update(c for c,*_ in decode(pinned(lab,r['label']),'room',(1,1)))
        require(counts==m['profiles']['room'][side]['classes'],side)
    return config,CLASSES['room'],dict(dev_sha256=pins[experiment][1],profiles=m['profiles'])

def sources():
    base=Path('Tools/train_six_transfer.py').read_bytes()
    guard=Path('Tools/train_six_transfer_bounded.ps1').read_bytes()
    if sha256(base).hexdigest()!='ffbe8768e1d1f4a8fba13235b29b74c79b94da0294787a4921579f047a042a93' or sha256(guard).hexdigest()!='80ba5749b5f4b48a7eb9aa0821e82b423986f51b298c519a8a06bac28096e367':
        raise RuntimeError('Review changed transfer scripts')
    s=base.decode()
    s=s[:s.index('from train_six_dev')]+"""sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from room802_fit import prepare_room,pins

"""+s[s.index('def main():'):]
    s=s.replace('from windows_statue_training_policy import','sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Tools"))\nfrom windows_statue_training_policy import')
    s=s[:s.index('    dining=')]+"""    candidate=indoor=True
    profile='room'
    assert experiment in pins and args.run_id.startswith('room-win-')
"""+s[s.index("    assert receipt['experiment']"):]
    s=s[:s.index('        load_data=')]+"""        load_data=lambda profile:prepare_room(experiment)
        report['dataset_helper']=digest(ROOT/'Tools/room802_fit.py')
"""+s[s.index('        data,names,result'): ]
    s=s.replace('            dataset.NUM_THREADS=1', '''            dataset.NUM_THREADS=1
            def no_cache(*args,**kwargs):
                raise FileNotFoundError("fresh scan")
            dataset.load_dataset_cache_file=no_cache''')
    s=s[:s.index("                    split='train'")]+"""                    expected={side:sorted(Path(x) for x in (data.parent/(side+'.txt')).read_text().splitlines()) for side in ('train','valid')}
                    split,=[side for side,paths in expected.items() if paths==sorted(images)]
"""+s[s.index('                    counts=Counter'):]
    path=Path('.codex-tmp/train_room802.py')
    compile(s,str(path),'exec')
    guard=guard.replace(b'Tools/train_six_transfer.py',path.as_posix().encode()).replace(
        b'((statue|pet|bugs|room|plant|tree)(-716)?|(room|plant)-indoor|room-dining)',b'(room-base96|room-plus104)')
    return {path:s.encode(),Path('.codex-tmp/train_room802.ps1'):guard}

if __name__=='__main__':
    for k in pins:prepare_room(k)
    for path,data in sources().items():
        if path.resolve()!=Path.cwd()/path:raise ValueError(path)
        if not path.exists():
            with path.open('xb') as stream:stream.write(data)
        if path.read_bytes()!=data:raise ValueError(path)
    print(path.resolve())
