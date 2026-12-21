"""Replay new weights against exactly the previously measured images and service."""
from pathlib import Path
import json
from windows_statue_training_policy import ROOT,digest
from silver_fit import pinned,save,target
from positive_fit import report

def references():
    for name,h in [
        ("bugs-silver-fit-20261221","b67b971fdb3b734bc2405cf02d6fd897f7485adf1e0879cc97cb3f437df6e966"),
        ("bugs-contrast-20261221","d6d96de5184eca36d613a6f8eded417b9e3fd5eb664dab8fe332bdc1d3b2a3bc")]:
        yield json.loads(pinned(ROOT/"Reports"/name/"evidence.json",h))["models"]

def prepare():
    old=report.parent/"bugs-silver-fit-20261221"
    ps=pinned(old/"paired.ps1","d0ede502848541b4f8eb9f6a1a0a5f82edbc5b5f22527fecdf93398e70c27ca7")
    py=pinned(old/"paired.py","1982e065d852f4b6c875c5559d515c9398ffe8cd9f36978052e76c4d02f646d8")
    save(report/"paired.ps1",ps.replace(old.as_posix().encode(),report.as_posix().encode()).replace(b"silverfish-",b"positive-"))
    save(report/"paired.py",py.replace(b"silver_compare",b"positive_compare").replace(b"silverfish-",b"positive-"))

def evaluate(result,artifacts,run,guard):
    import positive_fit,silver_fit
    from compare_candidates_716 import replay
    positive_fit.contrast=ROOT/positive_fit.contrast
    silver_fit.batch=ROOT/silver_fit.batch
    base,contrast=references()
    named={"original":(target/"bugs",base[1]["sets"]["original"])}
    for prefix,refs,rows in [("negative",base,((r,b"") for r in silver_fit.bindings())),
                             ("positive",contrast,positive_fit.rows())]:
        for row,label in rows:
            key=row["key"]
            name=prefix+"-"+row["side"]
            path,_=named.setdefault(name,(run/name,refs[1]["sets"][row["side"]]))
            batch=silver_fit.batch if prefix=="negative" else positive_fit.contrast
            raw=pinned(ROOT/".codex-tmp/yolo-training"/batch.name/"frames"/(key+".jpg"),row["frame"])
            save(path/"valid/images"/(key+".jpg"),raw)
            save(path/"valid/labels"/(key+".txt"),label)
    assert len(named)==5
    result["evaluator"]=digest(Path(__file__))
    result["replay"]=digest(ROOT/"Tools/compare_candidates_716.py")
    assert result["replay"]=="7f92963d39a74a27f85bf95b6cb1a800155074fc6539b8c40f0c9c5f4a83ba9e"
    folder=artifacts.parent/"bugs-win-positive-20261221-r1"
    fit=json.loads((folder/"report.json").read_bytes())
    best=folder/"best.pt"
    assert fit["dev"]==result["plan_sha256"] and digest(best)==fit["best"]
    entry=dict(tag="positive",best=fit["best"],sets={})
    for name,(path,ref) in named.items():
        guard.check(force=True)
        r=replay("bugs",path/"bugs.yaml",fit["names"],best,run,guard,ref["frames"])
        assert r["inputs"]==ref["inputs"] and r["max_det"]==ref["max_det"]
        for k,f in r["frames"].items():
            assert all(f[t]==ref["frames"][k][t] for t in ("image","truth"))
        entry["sets"][name]=r
    result["models"].append(entry)
if __name__=="__main__":prepare()
