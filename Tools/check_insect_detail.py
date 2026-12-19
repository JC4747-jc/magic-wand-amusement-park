"""Offline label round-trip for the six new review candidates."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

out = Path("Reports/insect-detail-20261219")


def verify(local=False):
    if not __debug__:
        raise RuntimeError("Assertions required")
    meta = json.loads((out/"binding.json").read_bytes())
    assert meta["classes"] == ["Cockroach","Spider"] and meta["split"] is None
    assert not meta["training_approved"] and not meta["independent_review_verified"]
    items = meta["records"]
    assert len(items) == len({t["key"] for t in items}) == len({t["group"] for t in items}) == 17
    keep = [t for t in items if t["status"]=="pending-review"]
    assert Counter(len(t["gt"]) for t in keep)=={0:2,1:2,2:1,4:1}
    assert all(t["status"]=="hold" and "label" not in t and "gt" not in t for t in items if t not in keep)
    path=out/"labels.zip"
    assert sha256(path.read_bytes()).hexdigest()==meta["labels"]
    with ZipFile(path) as z:
        assert sorted(z.namelist())==sorted("bugs/labels/"+t["key"]+".txt" for t in keep)
        for t in keep:
            assert min(t["distance"],t["frame_distance"]) > 7
            assert t["license"]=="https://creativecommons.org/publicdomain/zero/1.0/"
            raw=z.read("bugs/labels/"+t["key"]+".txt")
            assert sha256(raw).hexdigest()==t["label"]
            assert (not raw)==(t["taxon"]=="Lepisma saccharinum")
            for line,(name,box) in zip(raw.splitlines(),t["gt"],strict=True):
                cls,x,y,w,h=map(float,line.split())
                assert cls==1 and name=="Spider" and w>0 and h>0
                coords=[640*(x-w/2),480*(y-h/2),640*(x+w/2),480*(y+h/2)]
                assert max(abs(a-b) for a,b in zip(coords,box,strict=True))<.00001
                l,u,r,b=t["content"]
                assert l<=box[0]<box[2]<=r and u<=box[1]<box[3]<=b
            if local:
                folder = Path(".codex-tmp/yolo-training/insect-detail-20261219")
                for directory,field in [(folder,"sha256"),(folder/"frames","frame")]:
                    assert sha256((directory/(t["key"]+".jpg")).read_bytes()).hexdigest()==t[field]
    return sha256((out/"binding.json").read_bytes()).hexdigest()


if __name__=="__main__":
    print(verify("--local" in sys.argv))
