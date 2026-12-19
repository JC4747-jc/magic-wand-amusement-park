"""Bounded CC0 development intake using cached observations and no blind pixels."""
from pathlib import Path
import io, json, re, subprocess, time, sys
from PIL import Image
from collect_six_reserve import download, guard, root
from source_boundary794 import development, inventory, fingerprints, identities, aliases, sha, require
from check_spider_pair import signature
from materialize_six_candidates import target

folder = root/"insect-detail-20261219"
cache = root/"bug-confusers-20261218"
report = Path("Reports/insect-detail-20261219")
host = "https://inaturalist-open-data.s3.amazonaws.com/photos/"


def boundaries():
    dev, _ = development()
    queues, _, blind, _ = inventory()
    seen = set.union(*(x[2] for x in dev.values()))
    for values in blind.values():
        seen.update(fingerprints(identities(values)))
    reserved = {r["hash"] for q in queues for r in q["mapping"]}
    ids = set()
    for path in [*Path("TrainingData").glob("bugs*.json"), *root.glob("bugs-*/acquisition.json"),
                 cache/"acquisition.json"]:
        ids.update(re.findall(rb"(?:inat-photo-|inat-observer-|observations/|photos/)[0-9]+",path.read_bytes()))
    known = []
    for key,(side,h,_,_) in dev.items():
        if key.startswith("bugs/"):
            require(side in ("train","valid") and h not in reserved,key)
            raw = (target/"bugs"/side/"images"/(key.split("/")[1]+".jpg")).read_bytes()
            require(sha(raw)==h,key)
            known.append(signature(raw))
    require(len(known)==228,"development count")
    return seen,ids,known


def options(path,taxon,indices=None):
    raw = path.read_bytes()
    for i,obs in enumerate(json.loads(raw)["results"]):
        if indices is not None:
            if i not in indices or 47118 not in obs["taxon"]["ancestor_ids"]:
                continue
            taxon=obs["taxon"]["name"]
        if obs.get("quality_grade")!="research" or (obs.get("taxon") or {}).get("name")!=taxon:
            continue
        for photo in (obs["photos"] if indices else reversed(obs["photos"])):
            if photo.get("license_code")!="cc0" or not photo.get("attribution"):
                continue
            pid = str(int(photo["id"]))
            if not re.fullmatch(re.escape(host+pid)+r"/square\.jpe?g",photo["url"],re.I):
                continue
            yield dict(key="inat-photo-"+pid, author=obs["user"]["login"],
                       group="inat-observer-"+str(obs["user"]["id"]),taxon=taxon,
                       page="https://www.inaturalist.org/observations/"+str(obs["id"]),
                       attribution=photo["attribution"],license="https://creativecommons.org/publicdomain/zero/1.0/",
                       query=sha(raw),url=photo["url"].replace("/square.","/large."))
            break


def tokens(row):
    return fingerprints(identities(aliases([row["author"],row["group"],row["page"]])|{"id:"+row["key"]}))


def screen(row,seen,ids):
    return (row["author"] and not tokens(row)&seen and
            not any(s.encode() in ids for s in (row["key"],row["group"],row["page"].split(".org/")[1],
                                              row["key"].replace("inat-photo-","photos/"))))


def fetch():
    guard()
    seen,ids,known = boundaries()
    folder.mkdir(exist_ok=True)
    log = folder/"intake.json"
    require(not log.exists(),"already collected")
    start = time.monotonic()
    rows = []
    attempts = 0
    for i,taxon,limit in [(1,"Eratigena atrica",3),(2,"Tegenaria domestica",3),
                          (4,"Lepisma saccharinum",3),(0,"Pholcus phalangioides",2)]:
        count = 0
        for row in options(cache/f"query-{i}.json",taxon):
            if count>=limit or attempts>=12 or time.monotonic()-start>110:
                break
            if not screen(row,seen,ids):
                continue
            guard()
            path = folder/(row["key"]+".jpg")
            if not path.exists():
                time.sleep(.75)
                attempts+=1
                try:
                    raw = download(row["url"],1300000)
                except subprocess.SubprocessError:
                    continue
                with path.open("xb") as stream:
                    stream.write(raw)
            raw = path.read_bytes()
            if fingerprints({"sha:"+sha(raw)}) & seen:
                continue
            with Image.open(io.BytesIO(raw)) as im:
                if im.format!="JPEG" or max(im.size)>1600 or im.getexif().get(274,1)!=1:
                    continue
                size=list(im.size)
            sig=signature(raw)
            dist=min((a^b).bit_count() for old in known for a in old for b in sig)
            if dist<=7:
                continue
            seen.update(tokens(row))
            known.append(sig)
            rows.append(dict(row,size=size,sha256=sha(raw),distance=dist))
            print(len(rows)-1,row["key"],taxon,size,dist,flush=True)
            count+=1
    require(rows,"no new photos")
    with log.open("x",encoding="utf8") as stream:
        json.dump(rows,stream,indent=2)


def pairs(second=False):
    guard()
    path=folder/("twospiders.json" if second else "mates.json")
    pin="d734a93eae85e942c44c4080a4f180cfa6374fc6671a7b2bfcbc874a26b2e367" if second else "10e84db3d60a5519d2dcd0a67125b0e39ea1f0f7724bd6c9155eb0a816df7fa4"
    require(sha(path.read_bytes())==pin,"query")
    seen,ids,known=boundaries()
    earlier=json.loads((folder/"intake.json").read_bytes())
    if second:
        earlier.extend(json.loads((folder/"pairs.json").read_bytes()))
    for item in earlier:
        seen.update(tokens(item))
        known.append(signature((folder/(item["key"]+".jpg")).read_bytes()))
    rows=[]
    for item in options(path,None,[2,3,5,6] if second else [1,3,4,5,7,11]):
        if not screen(item,seen,ids):
            continue
        guard()
        file=folder/(item["key"]+".jpg")
        if not file.exists():
            time.sleep(.8)
            try:
                data=download(item["url"],1300000)
            except subprocess.SubprocessError:
                continue
            with file.open("xb") as f:
                f.write(data)
        data=file.read_bytes()
        if fingerprints({"sha:"+sha(data)}) & seen:
            continue
        with Image.open(io.BytesIO(data)) as im:
            if im.format!="JPEG" or max(im.size)>1600 or im.getexif().get(274,1)!=1:
                continue
            size=list(im.size)
        sig=signature(data)
        dist=min((a^b).bit_count() for old in known for a in old for b in sig)
        if dist<=7:
            continue
        known.append(sig)
        seen.update(tokens(item))
        rows.append(dict(item,size=size,sha256=sha(data),distance=dist))
        print(item["key"],dist,flush=True)
    require(rows,"no pairs")
    with (folder/("two.json" if second else "pairs.json")).open("x",encoding="utf8") as f:
        json.dump(rows,f,indent=2)


if __name__=="__main__":
    if sys.argv[1:]==["--fetch"]:
        fetch()
    elif sys.argv[1:]==["--pairs"]:
        pairs()
    elif sys.argv[1:]==["--two"]:
        pairs(True)
