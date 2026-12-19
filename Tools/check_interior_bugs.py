"""Offline review-bundle integrity, including reverse projection and local provenance."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,sys,math

out=Path("Reports/bugs-interior-20261219")
def digest(data):return sha256(data).hexdigest()

def verify(local=False):
    if not __debug__:raise RuntimeError("Assertions required")
    raw=(out/"binding.json").read_bytes()
    meta=json.loads(raw)
    assert meta["classes"]==["Cockroach","Spider"] and meta["split"] is None
    assert meta["independent_review_verified"] is False and meta["training_approved"] is False
    rows=meta["records"]
    for k in ("group","key","page","frame","sha256"):
        assert len({r[k] for r in rows})==len(rows)
    path=out/"labels.zip"
    assert digest(path.read_bytes())==meta["labels"]
    keep=[r for r in rows if r["status"]=="pending-review"]
    if local:
        from interior_bug_frames import frames,dest
        rebuilt=list(frames())
        assert len(rows)==len(rebuilt)
        for a,b in zip(rows,rebuilt,strict=True):
            assert all(a[k]==v for k,v in b.items())
    with ZipFile(path) as z:
        assert sorted(z.namelist())==sorted("bugs/labels/"+r["key"]+".txt" for r in keep)
        for r in rows:
            assert r["license"] in ("cc0","cc-by") and r["attribution"] and r["note"]
            assert r["distance"]>7 and r["frame_distance"]>7
            if r["status"]=="hold":
                assert not any(k in r for k in ("label","gt","overlay"))
                continue
            assert r in keep and r["gt"]
            if local:
                assert digest((dest/"overlay"/(r["key"]+".png")).read_bytes())==r["overlay"]
            b=z.read("bugs/labels/"+r["key"]+".txt")
            assert digest(b)==r["label"]
            for line,(name,box) in zip(b.splitlines(),r["gt"],strict=True):
                cls,x,y,w,h=map(float,line.split())
                assert cls==meta["classes"].index(name)
                assert all(math.isfinite(t) and 0<t<=1 for t in (x,y,w,h))
                coords=[640*(x-w/2),480*(y-h/2),640*(x+w/2),480*(y+h/2)]
                assert max(abs(a-b) for a,b in zip(coords,box,strict=True))<.00001
                l,u,R,B=r["content"]
                assert l<=box[0]<box[2]<=R and u<=box[1]<box[3]<=B
    pair,=[r for r in keep if r["key"]=="inat-photo-281400452"]
    assert [g[0] for g in pair["gt"]]==["Spider","Spider"]
    assert pair["gt"][0][1][3]<pair["gt"][1][1][1]
    assert (len(rows),len(keep),sum(len(r["gt"]) for r in keep))==(11,7,9)
    return digest(raw)

if __name__=="__main__":print(verify("--local" in sys.argv))
