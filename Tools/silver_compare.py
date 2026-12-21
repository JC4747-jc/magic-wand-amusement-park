"""Paired SceneRouter replay with disjoint train-negative and dev reports."""
from silver_fit import batch, report, save, bindings, pinned, target, sha, canonical
from pathlib import Path
import json

def prepare():
    spec=pinned(batch/"probe.py","7ee9ab8963842f45f0b970dc043ad1d823f27391adf382cb3fdeabc70b8072fc").decode()
    ps=pinned(batch/"run.ps1","9c2758977af26632d35124847c414a9f142b4a973b4ff59126f24b5c073e0724")
    ps=ps.replace(b"Reports/silverfish-20261221/probe.py",b"Reports/bugs-silver-fit-20261221/paired.py")
    assert ps.count(b"/paired.py")==2
    save(report/"paired.ps1",ps)
    worker=spec[:spec.index("    PLAN =")]+"""    sys.path.insert(0,str(ROOT/'Tools'))
    from silver_compare import evaluate
    PLAN = Path(__file__).resolve().with_name("candidate.json")
    plan = dict(protected_inputs={str(PLAN):digest(PLAN)}, limitations='Development replay only')
"""+spec[spec.index("    run, artifacts ="):spec.index("        for spec in plan")]+"""        evaluate(report,artifacts,run,guard)
"""+spec[spec.index("        assert fingerprint()"):spec.index("    print(json.dumps({'status'")]+"""
if __name__=='__main__': main()
"""
    compile(worker,"paired","exec")
    save(report/"paired.py",worker.encode())

def evaluate(result,artifacts,run,guard):
    from compare_candidates_716 import replay
    from windows_statue_training_policy import ROOT,digest
    import silver_fit
    silver_fit.batch=ROOT/batch
    plan=json.loads((ROOT/report/"candidate.json").read_bytes())
    original={Path(k).name:img for k,side,img,_ in plan["records"] if side=="valid"}
    assert len(original)==16
    sets={"original":(target/"bugs",original)}
    for row in bindings():
        key=row["key"]
        folder,subset=sets.setdefault(row["side"],(run/row["side"],{}))
        raw=pinned(ROOT/".codex-tmp/yolo-training/silverfish-20261221/frames"/(key+".jpg"),row["frame"])
        save(folder/"valid/images"/(key+".jpg"),raw)
        save(folder/"valid/labels"/(key+".txt"),b"")
        subset[key]=row["frame"]
    result["evaluator"]=digest(Path(__file__))
    result["replay"]=digest(ROOT/"Tools/compare_candidates_716.py")
    for tag,base in [("original","bugs-win-source-20261219-r1"),("silver","bugs-win-silver-20261221-r1")]:
        folder=artifacts.parent/base
        fit=json.loads((folder/"report.json").read_bytes())
        best=folder/"best.pt"
        assert fit["best"]==digest(best) and not fit["accepted_for_deployment"]
        if tag=="original":
            assert fit["best"]=="005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe"
            reference=fit
        assert fit["options"]==reference["options"] and fit["source"]==reference["source"]
        assert fit["loaded"]["valid"]==reference["loaded"]["valid"]
        entry=dict(tag=tag,best=fit["best"],sets={})
        for name,(path,subset) in sets.items():
            guard.check(force=True)
            r=replay("bugs",path/"bugs.yaml",fit["names"],best,run,guard,subset)
            assert {k:f["image"] for k,f in r["frames"].items()}==subset
            entry["sets"][name]=r
        result["models"].append(entry)
if __name__=="__main__":prepare()
