"""Small local development batch. Never open reserved photos."""
import sys, json, time, subprocess, io
from pathlib import Path
sys.path.insert(0, "Tools")
from bug_source_intake import (guard, boundaries, root, target, options, screen,
    cache, sha, signature, tokens, Image, fingerprints)
from bug_review import tags
assert __debug__
dst = root/"silverfish-20261221"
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
for i,taxon,pin,limit in [(4,"Lepisma saccharinum","a47943df62944013c814a691b62fa7750b2327c31b52a909d088f44382312fb7",6),
                         (3,"Scutigera coleoptrata","3603a2bc79add67dfed9cab190bd074ea6baa05bbe989574a2c98b43604164fa",4)]:
    src=cache/f"query-{i}.json"
    assert sha(src.read_bytes())==pin
    count=0
    for row in options(src,taxon):
        if count>=limit or attempts>=16 or time.monotonic()-start>110:break
        if not screen(row,seen,ids):continue
        guard()
        path=dst/(row["key"]+".jpg")
        if not path.exists():
            if "--fetch" not in sys.argv:continue
            time.sleep(.8)
            attempts+=1
            try:raw=download(row["url"],1300000)
            except subprocess.SubprocessError as exc:
                print(row["key"],type(exc).__name__)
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
log=dst/"intake.json"
payload=json.dumps(rows,indent=2).encode()
if not log.exists():
    with log.open("xb") as f:f.write(payload)
assert log.read_bytes()==payload
