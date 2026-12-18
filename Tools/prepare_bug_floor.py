"""Derive temporary bounded diagnostic workers, leaving archived scripts intact."""
from pathlib import Path
from hashlib import sha256

def derive(src,dst,pin,patches):
    source=Path('Tools')/src
    target=source.with_name(dst)
    b=source.read_bytes()
    if sha256(b).hexdigest()!=pin:raise ValueError(src)
    for old,new in patches:
        if b.count(old.encode())!=1:raise ValueError(old)
        b=b.replace(old.encode(),new.encode())
    if not target.exists():
        with target.open('xb') as f:f.write(b)
    if target.read_bytes()!=b:raise ValueError(dst)
    print(dst,sha256(b).hexdigest())

if __name__=='__main__':
    derive('compare_bug_dev.py','local_bug_floor.py','972592e36c09bb81cb80f4b5fe01df304ad1ad9838ef294a77dab081384a3e29',[
        ("args.run_id.startswith('six-win-compare-')","args.run_id.startswith('six-win-compare-bugfloor-')"),
        ("assert prev['sha256']", "assert 'confidence' not in profiles['bugs']\n        assert prev['sha256']"),
        ("dev=run/'bugs.json'", "from dataclasses import replace\n        cfg=replace(cfg,conf=.05)\n        dev=run/'bugs.json'")])
    derive('compare_six_bounded.ps1','local_bug_floor.ps1','82c3db4552141c22aeb6602ab8bc1f461652097d444bf46a3c5a057c38c8babb',[
        ("'Tools/compare_bug_dev.py'","'Tools/local_bug_floor.py'"),
        ("$Experiment='six-compare'","if(!$BugAudit){throw 'BugAudit only'}\n$Experiment='six-compare'")])
