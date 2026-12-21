"""Small local development batch. Never open reserved photos."""
import sys, json, time, subprocess, io
from pathlib import Path
sys.path.insert(0, "Tools")
from bug_source_intake import (guard, boundaries, root, target, options, screen,
    cache, sha, signature, tokens, Image, fingerprints)
from bug_review import tags
assert __debug__
dst = root/"bugs-contrast-20261221"
dst.mkdir(exist_ok=True)
guard()
seen, ids, known = boundaries()
queue = Path("Reports/bugs-review-20261219/queue.json").read_bytes()
assert sha(queue)=="bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802"
for r in json.loads(queue)["records"]:
    seen.update(tags(r))
manifest = Path("Reports/six786-20261219/manifest.json").read_bytes()
assert sha(manifest)=="916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946"
for r in json.loads(manifest)["records"]:
    if r["key"].startswith("bugs/") and not r["path"].startswith(target.name+"/"):
        raw = (target.parent/r["path"]).read_bytes()
        assert sha(raw)==r["image"]
        known.append(signature(raw))
print("Prior signatures",len(known))
from collect_six_reserve import download
rows=[]
start=time.monotonic()
attempts=0
from silver_fit import bindings
for prior in bindings():
    seen.update(tokens(prior))
    raw=(root/"silverfish-20261221/frames"/(prior["key"]+".jpg")).read_bytes()
    assert sha(raw)==prior["frame"]
    known.append(signature(raw))
wanted={r["key"] for r in json.loads(Path(__file__).with_name("binding.json").read_bytes())["records"]}
for i,taxon,limit in [(0,"Blatta orientalis",6),(1,"Tegenaria domestica",6),(2,"Zosis geniculata",3)]:
    src=[dst/"orientalis-p7.json",cache/"query-2.json",root/"bugs-interior-20261219/q4.json"][i]
    if not src.exists() and "--fetch" in sys.argv and i==0:
        url="https://api.inaturalist.org/v1/observations?quality_grade=research&photo_license=cc0&page=7&per_page=5&order_by=created_at&taxon_name=Blatta+orientalis"
        payload=subprocess.run(["curl.exe","-fsS","--compressed","--max-time","42","--max-filesize","1000000",url],check=True,capture_output=True,timeout=45).stdout
        assert len(payload)<1200000 and json.loads(payload)["results"]
        src.write_bytes(payload)
    print(taxon,sha(src.read_bytes()))
    count=0
    for row in sorted(options(src,taxon),key=lambda r:r["key"] in {"inat-photo-653812537","inat-photo-640964060"}):
        if count>=limit:break
        if row["key"] not in wanted or not screen(row,seen,ids):continue
        row["url"]=row["url"].replace("/large.","/medium.")
        guard()
        path=dst/(row["key"]+".jpg")

        if not path.exists():
            if "--fetch" not in sys.argv or attempts>=14 or time.monotonic()-start>170:continue
            time.sleep(.8)
            attempts+=1
            try:
                raw=subprocess.run(["curl.exe","-fsS","--connect-timeout","8","--max-time","56","--max-filesize","900000",row["url"]],capture_output=True,check=True,timeout=59).stdout
            except subprocess.SubprocessError as exc:
                print(row["key"],type(exc).__name__,exc.stderr[:150])
                continue
            with path.open("xb") as f:f.write(raw)
        raw=path.read_bytes()
        if fingerprints({"sha:"+sha(raw)}) & seen:continue
        with Image.open(io.BytesIO(raw)) as im:
            if im.format!="JPEG" or max(im.size)>1600 or im.getexif().get(274,1)!=1:continue
            im.verify()
        sig=signature(raw)
        dist=min((a^b).bit_count() for old in known for a in old for b in sig)
        if dist<=7:continue
        known.append(sig)
        seen.update(tokens(row))
        side="dev-eval" if count%3==0 else "train-candidate"
        rows.append(dict(row,side=side,sha256=sha(raw),distance=dist))
        print(row["key"],taxon,side,dist)
        count+=1
assert rows
log=dst/"expanded.json"
payload=json.dumps(rows,indent=2).encode()
if not log.exists():
    with log.open("xb") as f:f.write(payload)
assert log.read_bytes()==payload
