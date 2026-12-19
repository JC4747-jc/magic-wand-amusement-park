"""Derive a separate bounded 960 pass, keeping the completed 640 worker pinned."""
from pathlib import Path
from hashlib import sha256
from launch_cut61 import launcher as original

def sources():
    raw=Path('Tools/probe_cut61.py').read_bytes()
    if sha256(raw).hexdigest()!='70a7df5ee773f5f2e47f2b62eae034fd3667654dc1b659bf2e84d8e617cbac7c':
        raise ValueError('Check source before comparison')
    s=raw.decode()
    start=s.index("                if r['split']=='added':")
    end=s.index("                reply,_=low.infer",start)
    s=s[:start]+"""                direct,_=router.infer(frame)
                assert direct['status']=='OK' and direct['weights_sha256']==h
                standard=[[d['class'],d['confidence'],d['bbox']] for d in direct['detections']]
"""+s[end:]
    s=s.replace('six-win-compare-cut61-','six-win-compare-cut960-')
    s=s.replace("        report['confidence_floor']", """        cfg=replace(cfg,imgsz=960)
        report['settings']=vars(cfg)
        report['confidence_floor']""")
    worker=Path('.codex-tmp/probe_cut960.py')
    s="import sys, pathlib\nsys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Tools'))\n"+s
    compile(s,str(worker),'exec')
    return {worker:s.encode(),Path('.codex-tmp/launch_cut960.ps1'):original().replace(b'Tools/probe_cut61.py',worker.as_posix().encode())}

if __name__=='__main__':
    for path,data in sources().items():
        if path.resolve()!=Path.cwd()/path:raise ValueError(path)
        if not path.exists():
            with path.open('xb') as f:f.write(data)
        if path.read_bytes()!=data:raise ValueError(path)
    print(path.resolve())
