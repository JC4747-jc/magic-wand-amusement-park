"""Build and verify a six-negative delta over the source-isolated insect fit."""
import json
from pathlib import Path
from zipfile import ZipFile
from bugs_source_candidate import build, target, canonical, pinned, sha
from launch_bugs_source import launcher
from bug_source_intake import tokens
from source_boundary794 import inventory, identities, fingerprints

assert __debug__
extra=target.parent/"bugs-silver-20261221"
batch=Path("Reports/silverfish-20261221")
report=Path("Reports/bugs-silver-fit-20261221")

def save(p,raw):
    assert p.resolve()==p.absolute()
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():
        with p.open("xb") as f:f.write(raw)
    assert p.read_bytes()==raw

def bindings():
    for prefix,h in [("", "43fc2dbb5a8a0aaeb0b1c8c150865cb1a0080c0e9182f18a03b1e2a04bb2777b"),
                     ("long-", "53f971359def59ce8e5eee13797dceb93fd05257b503fa802e930913abacfdc7")]:
        b=json.loads(pinned(batch/(prefix+"binding.json"),h))
        assert b["classes"]==["Cockroach","Spider"]
        zpath=batch/(prefix+"labels.zip")
        pinned(zpath,b["labels_sha256"])
        with ZipFile(zpath) as z:
            for row in b["records"]:
                assert not row["boxes"] and z.read(row["label"])==b"" and row["label_sha256"]==sha(b"")
                yield row

def extend(record):
    assert sha(canonical(record))=="98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c"
    original=target.parent/record["folder"]
    files={k:pinned(original/k,h) for k,h in record["hashes"].items()}
    train=files["train.txt"].decode().splitlines()
    src=json.loads(Path("Reports/source-boundary794-20261219/source-tokens.json").read_bytes())["data"]
    _,_,blind,_=inventory()
    seen=set().union(*src.values(),*(fingerprints(identities(x)) for x in blind.values()))
    images={x[2] for x in record["records"]}
    held=[]
    for row in bindings():
        k=row["key"]
        group=tokens(row)
        assert not group&seen and row["frame"] not in images
        images.add(row["frame"])
        seen.update(group)
        if row["side"]=="dev-eval":
            held.append(k)
            continue
        assert row["side"]=="train-candidate"
        f=extra/"bugs/train/images"/(k+".jpg")
        raw=pinned(Path(".codex-tmp/yolo-training/silverfish-20261221/frames")/f.name,row["frame"])
        save(f,raw)
        save(extra/"bugs/train/labels"/(k+".txt"),b"")
        train.append(str(f))
        record["records"].append(["bugs/"+k,"train",row["frame"],sha(b"")])
    assert len(held)==3 and len(set(train))==len(train)==217
    assert not any(Path(p).stem in held+["inat-photo-710617067"] for p in train)
    files["train.txt"]=("\n".join(train)+"\n").encode()
    files["bugs.yaml"]=canonical(dict(json.loads(files["bugs.yaml"]),path=extra.as_posix()))
    for name,raw in files.items():save(extra/name,raw)
    record.update(folder=extra.name,hashes={k:sha(v) for k,v in files.items()},excluded_new_eval=held)
    record["count"]["train"]=len(train)
    save(report/"candidate.json",canonical(record))
    return extra/"bugs.yaml",record

def generate():
    extend(build())
    worker=pinned(Path("Tools/train_bugs_source.py"),"3f93076cf736515c2d5d3242a22324ff32173360d6cb5cc8d35db5207b508658").decode()
    worker=worker.replace("from windows_statue","sys.path.insert(0,'Tools')\nfrom silver_fit import extend,extra\nfrom windows_statue")
    worker=worker.replace('return dataset_root.parent / record["folder"] / "bugs.yaml", record','return extend(record)')
    worker=worker.replace('assert Path(path).parent==dataset_root/', 'base=extra if Path(path).is_relative_to(extra) else dataset_root\n                    assert Path(path).parent==base/').replace('label=dataset_root/','label=base/')
    worker=worker.replace("bugs-source' and args.run_id.startswith('bugs-win-source-","bugs-silver' and args.run_id.startswith('bugs-win-silver-")
    worker=worker.replace("dataset_helper=digest", "delta_helper=digest(ROOT/'Tools/silver_fit.py'),dataset_helper=digest")
    compile(worker,"silver-worker","exec")
    name=b".codex-tmp/fit-silver-20261221.py"
    save(Path(name.decode()),worker.encode())
    ps=launcher().replace(b"Tools/train_bugs_source.py",name).replace(b"^bugs-source",b"^bugs-silver")
    save(Path(".codex-tmp/fit-silver-20261221.ps1"),ps)
    print(sha(worker.encode()),sha(ps))
if __name__=="__main__":generate()
