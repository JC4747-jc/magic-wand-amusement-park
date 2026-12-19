"""Audit actual label cardinality in the source-isolated development split."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json,sys
from zipfile import ZipFile
from materialize_six_candidates import target,CLASSES,canonical
from review_spiders import save

out=Path("Reports/bugs-multiple-20261219")
def digest(b):return sha256(b).hexdigest()

def coverage():
    if not __debug__:raise RuntimeError("enable checks")
    raw=Path("Reports/source-boundary794-20261219/candidate.json").read_bytes()
    assert digest(raw)=="98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c"
    counts={"train":Counter(),"valid":Counter()}
    records=json.loads(raw)["records"]
    assert len(records)==len(set(k for k,*_ in records))==227
    for k,s,im,lab in records:
        name=k.split("/")[1]
        base=target/"bugs"/s
        b=(base/"labels"/(name+".txt")).read_bytes()
        assert digest(b)==lab and digest((base/"images"/(name+".jpg")).read_bytes())==im
        lines=b.splitlines()
        key="multiple" if len(lines)>1 else CLASSES["bugs"][int(lines[0].split()[0])] if lines else "empty"
        counts[s][key]+=1
    assert counts=={"train":{"empty":48,"Cockroach":68,"Spider":95},"valid":{"empty":1,"Cockroach":8,"Spider":7}}
    return dict(candidate=digest(raw),counts=counts,multiple=0)

def verify():
    assert coverage()==json.loads((out/"coverage.json").read_bytes())
    meta=json.loads((out/"binding.json").read_bytes())
    assert meta["classes"]==CLASSES["bugs"]==["Cockroach","Spider"]
    assert meta["split"] is None and not meta["training_approved"] and not meta["independent_review_verified"]
    rows=meta["records"]
    assert len(rows)==9 and Counter(r["status"] for r in rows)=={"pending-review":4,"hold":5}
    keep=[r for r in rows if r["status"]=="pending-review"]
    assert Counter(n for r in keep for n,_ in r["gt"])=={"Spider":2,"Cockroach":3}
    assert [r["key"] for r in keep if len(r["gt"])==2]==["inat-photo-516418164"]
    assert len({r["group"] for r in keep})==3
    assert rows[0]["group"]==rows[3]["group"] and rows[0]["page"]==rows[3]["page"]
    assert len(rows)==len(set(r["key"] for r in rows))==len(set(r["frame"] for r in rows))
    path=out/"labels.zip"
    assert digest(path.read_bytes())==meta["labels"]
    with ZipFile(path) as z:
        assert sorted(z.namelist())==sorted("bugs/labels/"+r["key"]+".txt" for r in rows if r["status"]=="pending-review")
        for r in rows:
            assert r["license"]=="https://creativecommons.org/publicdomain/zero/1.0/"
            if r["status"]=="hold":
                assert "label" not in r and "gt" not in r
                continue
            assert min(r["distance"],r["frame_distance"])>7 and r["gt"]
            b=z.read("bugs/labels/"+r["key"]+".txt")
            assert digest(b)==r["label"]
            for line,(name,box) in zip(b.splitlines(),r["gt"],strict=True):
                cls,x,y,w,h=map(float,line.split())
                assert cls==meta["classes"].index(name)
                coords=[640*(x-w/2),480*(y-h/2),640*(x+w/2),480*(y+h/2)]
                assert max(abs(a-b) for a,b in zip(coords,box,strict=True))<.00001
                l,u,R,B=r["content"]
                assert l<=box[0]<box[2]<=R and u<=box[1]<box[3]<=B
    print(digest((out/"binding.json").read_bytes()),meta["labels"])

if __name__=="__main__":
    if sys.argv[1:]==["--inventory"]:save(out/"coverage.json",canonical(coverage()))
    else:verify()
