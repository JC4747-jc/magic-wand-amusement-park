"""Offline review-bundle integrity, including reverse projection and local provenance."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,sys,math

out=Path("Reports/bugs-roach-groups-20261219")
def digest(data):return sha256(data).hexdigest()

def verify(local=False):
    if not __debug__:raise RuntimeError("Assertions required")
    raw=(out/"binding.json").read_bytes()
    meta=json.loads(raw)
    assert meta["classes"]==["Cockroach","Spider"] and meta["split"] is None
    assert meta["independent_review_verified"] is False and meta["training_approved"] is False
    rows=meta["records"]
    for k in ("key","frame","sha256"):
        assert len({r[k] for r in rows})==len(rows)
    sources={}
    for r in rows:
        assert sources.setdefault(r["group"],r["page"])==r["page"]
        if r['key']=='commons-40070042':
            assert r['crop']==[0,568,931,1200] and r['size']==[931,1200]
            assert r['content']==[0,23,640,457]
            assert r['license_url']=='https://creativecommons.org/licenses/by/2.0'
            assert r['page'].startswith("https://commons.wikimedia.org/wiki/File:")
        else:
            assert r['url'].endswith(('/medium.jpg','/medium.jpeg'))
            assert r["page"].startswith("https://www.inaturalist.org/observations/")
    path=out/"labels.zip"
    assert digest(path.read_bytes())==meta["labels"]
    keep=[r for r in rows if r["status"]=="pending-review"]
    if local:
        from roach_group_frames import frames,dest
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
    for r in keep:
        assert all(name=="Cockroach" for name,_ in r["gt"])
        assert len(set(tuple(b) for _,b in r["gt"]))==len(r["gt"])
    assert (len(rows),len(sources),len(keep),sum(len(r['gt']) for r in keep))==(13,11,10,11)
    assert [r['key'] for r in keep if len(r['gt'])>1]==['commons-40070042']
    return digest(raw)

if __name__=="__main__":print(verify("--local" in sys.argv))


