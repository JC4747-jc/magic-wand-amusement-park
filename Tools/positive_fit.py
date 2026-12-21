"""Positive-only delta over the silverfish fit, with unchanged validation list."""
from silver_fit import build, extend as silver, save, pinned, sha, canonical, target, tokens, bindings
from bugs261_candidate import build as earlier
from bug_review import tags
from source_boundary794 import inventory, identities, fingerprints
from pathlib import Path
from zipfile import ZipFile
import json

assert __debug__
report=Path("Reports/bugs-positive-fit-20261221")
contrast=report.parent/"bugs-contrast-20261221"
extra=target.parent/"bugs-positive-20261221"
def rows():
    doc=json.loads(pinned(contrast/"binding.json","32d4351d62edef9fc54b7ab8671665f996f75cf87d7ef35758df4cc93e89b796"))
    pinned(contrast/"labels.zip",doc["labels_sha256"])
    with ZipFile(contrast/"labels.zip") as z:
        for r in doc["records"]:
            if r["status"]=="hold":continue
            label=z.read(r["label"])
            assert sha(label)==r["label_sha256"]
            yield r,label

def extend(base):
    config,record=silver(base)
    assert sha(canonical(record))=="13589647bc9a05bc525e627cfa4da6d5d94e9e95b137835c9c60f890f3962dea"
    prior=earlier()
    assert sha(canonical(prior))=="43b3a5cc85506949e3e6217f1ff3c1f3725f7c1a809e5286e30ca1bda96e9367"
    assert prior["records"][:227]==record["records"][:227]
    assert prior["hashes"]["valid.txt"]==record["hashes"]["valid.txt"]
    files={k:pinned(config.parent/k,h) for k,h in record["hashes"].items()}
    train=files["train.txt"].decode().splitlines()
    held=record["excluded_new_eval"]
    src=json.loads(Path("Reports/source-boundary794-20261219/source-tokens.json").read_bytes())["data"]
    queue=json.loads(pinned(Path("Reports/bugs-review-20261219/queue.json"),"bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802"))
    _,_,blind,_=inventory()
    seen=set().union(*src.values(),*(fingerprints(identities(x)) for x in blind.values()),
                     *(tags(x) for x in queue["records"]),*(tokens(x) for x in bindings()))
    for key,side,h,lab in prior["records"][227:]:
        assert side=="train"
        if lab==sha(b""):continue
        f=target.parent/prior["folder"]/"train/images"/(Path(key).name+".jpg")
        pinned(f,h)
        pinned(f.parent.parent/"labels"/(f.stem+".txt"),lab)
        record["records"].append([key,side,h,lab])
        train.append(str(f))
    record["boxes"]=prior["boxes"]
    for r,label in rows():
        key=r["key"]
        assert not seen&tokens(r)
        seen.update(tokens(r))
        if r["side"]=="dev-eval":
            held.append(key)
            continue
        assert r["side"]=="train-candidate" and len(r["gt"])==1
        path=extra/"train/images"/(key+".jpg")
        raw=pinned(Path(".codex-tmp/yolo-training")/contrast.name/"frames"/path.name,r["frame"])
        save(path,raw)
        save(extra/"train/labels"/(key+".txt"),label)
        train.append(str(path))
        record["records"].append(["bugs/"+key,"train",sha(raw),sha(label)])
        record["boxes"]["train"].update([r["gt"][0][0]])
    assert len(held)==8 and len(set(train))==len(train)==254
    assert all(Path(f).stem not in held+["inat-photo-710617067"] for f in train)
    assert len({r[0] for r in record["records"]})==len({r[2] for r in record["records"]})==270
    files["train.txt"]=("\n".join(train)+"\n").encode()
    files["bugs.yaml"]=canonical(dict(json.loads(files["bugs.yaml"]),path=extra.as_posix()))
    for name,raw in files.items():save(extra/name,raw)
    record.update(folder=extra.name,hashes={k:sha(v) for k,v in files.items()})
    record["count"]["train"]=len(train)
    save(report/"candidate.json",canonical(record))
    return extra/"bugs.yaml",record

def generate():
    import silver_fit
    silver_fit.generate()
    _,record=extend(build())
    print(sha(canonical(record)),record["boxes"])
    path=Path(".codex-tmp/fit-silver-20261221.py")
    w=pinned(path,"69a8fc26ba62d2bbdffd37ffc0d5c01cd79ab923cb5346eb170a91629be86e08").decode()
    w=w.replace("silver_fit","positive_fit").replace("bugs-silver","bugs-positive").replace("bugs-win-silver","bugs-win-positive")
    w=w.replace('paths={Path(p) for p in ds.label_files}', '''paths={Path(p) for p in ds.label_files}
                allowed={Path(x) for x in (data.parent/(split+".txt")).read_text().splitlines()}''')
    w=w[:w.index("                    base=extra")]+'''                    allowed.remove(Path(path))
                    assert raw["im_file"]==path
                    label=Path(path).parent.parent/"labels"/(Path(path).stem+".txt")
'''+w[w.index("                    paths.remove(label)"):]
    w=w.replace("assert not paths and","assert not allowed and not paths and")
    compile(w,"positive","exec")
    save(path.with_name("fit-positive-20261221.py"),w.encode())
    ps=pinned(path.with_suffix(".ps1"),"38b1a76b8c1613d4f9405bf91d78e4330d3a5413b4365c3d8b4dffb25fca57b8")
    save(path.with_name("fit-positive-20261221.ps1"),ps.replace(b"silver",b"positive"))
if __name__=="__main__":generate()
