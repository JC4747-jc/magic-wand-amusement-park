"""Run the two fixed detectors on the two positive sets separately."""
from pathlib import Path
import json
from zipfile import ZipFile
from silver_fit import save,pinned
from windows_statue_training_policy import ROOT,digest

def evaluate(result,artifacts,run,guard):
    from compare_candidates_716 import replay
    here=Path(__file__).resolve().parent
    doc=json.loads(pinned(here/"binding.json","32d4351d62edef9fc54b7ab8671665f996f75cf87d7ef35758df4cc93e89b796"))
    sets={}
    with ZipFile(here/"labels.zip") as z:
        for row in doc["records"]:
            if row["status"]=="hold":continue
            key=row["key"]
            path,expected=sets.setdefault(row["side"],(run/row["side"],{}))
            raw=pinned(ROOT/".codex-tmp/yolo-training"/here.name/"frames"/(key+".jpg"),row["frame"])
            save(path/"valid/images"/(key+".jpg"),raw)
            label=path/"valid/labels"/(key+".txt")
            save(label,z.read(row["label"]))
            assert digest(label)==row["label_sha256"]
            expected[key]=row["frame"]
    result["evaluator"]=digest(Path(__file__))
    result["replay"]=digest(ROOT/"Tools/compare_candidates_716.py")
    for tag,base,pin in [
        ("original","bugs-win-source-20261219-r1","005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe"),
        ("silver","bugs-win-silver-20261221-r1","185c29586ab0f07fee5f845fe6daccf7bc648996916d4ab27a331347bcaa5f1b")]:
        best=artifacts.parent/base/"best.pt"
        assert digest(best)==pin
        entry=dict(tag=tag,best=pin,sets={})
        for name,(path,expected) in sets.items():
            guard.check(force=True)
            r=replay("bugs",path/"bugs.yaml",doc["classes"],best,run,guard,expected)
            assert {k:f["image"] for k,f in r["frames"].items()}==expected
            entry["sets"][name]=r
        result["models"].append(entry)
