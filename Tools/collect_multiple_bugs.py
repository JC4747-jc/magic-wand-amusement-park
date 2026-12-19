"""Bounded, explicitly requested public CC0 candidate collection, no model labels."""
from bug_source_intake import (root,folder,boundaries,screen,tokens,options,sha,guard,
    download,require,signature,fingerprints,Image,io,json,time,subprocess,sys)
from urllib.parse import urlencode

dest=root/"bugs-multiple-20261219"
queries=[("Blattodea","two cockroaches"),("Pholcus phalangioides","two"),
         ("Periplaneta americana","two"),("Blattella germanica","cockroaches"),
         ("Pholcidae","pair"),("Blattodea","pair of cockroaches"),
         (81769,"two"),(81769,"group"),(47118,"two spiders wall"),
         (47118,"two spiders house"),(47823,"two"),(81769,"kitchen"),
         (81769,"mating"),(81769,"pair"),(81769,"several"),
         (47118,"two spiders bathroom"),(47118,"pair wall"),(81769,"aggregation")]

def collect():
    guard()
    dest.mkdir(exist_ok=True)
    start=time.monotonic()
    seen,ids,known=boundaries()
    for r in json.loads((folder.parent.parent.parent/"Reports"/folder.name/"binding.json").read_bytes())["records"]:
        raw=(folder/(r["key"]+".jpg")).read_bytes()
        require(sha(raw)==r["sha256"],r["key"])
        known.extend([signature(raw),signature((folder/"frames"/(r["key"]+".jpg")).read_bytes())])
        seen.update(tokens(r))
    def get(file,url,cap):
        guard()
        if file.exists():return file.read_bytes()
        require(time.monotonic()-start<175,"budget")
        time.sleep(1)
        try: data=download(url,cap)
        except subprocess.SubprocessError as e:
            print(file.name,str(getattr(e,"returncode",None)),flush=True)
            return None
        with file.open("xb") as f:f.write(data)
        return data
    if sys.argv[1:]==["--queries"]:
        for j,(taxon,q) in enumerate(queries):
            params=dict(quality_grade="research",photo_license="cc0",per_page=24)
            if isinstance(taxon,str):params["taxon_name"]=taxon
            params.update(q=q,search_on="description")
            if isinstance(taxon,int):params["taxon_id"]=taxon
            url="https://api.inaturalist.org/v1/observations?"+urlencode(params)
            data=get(dest/f"query-{j}.json",url,2600000)
            if not data:continue
            for i,o in enumerate(json.loads(data)["results"]):
                print(j,i,o["taxon"]["name"],(o.get("description") or "")[:72].replace("\n"," "),flush=True)
        return
    require(sys.argv[1]=="--photos" and 1<=len(sys.argv[2:])<=16,"max 16")
    rows=[]
    for arg in sys.argv[2:]:
        j,i=map(int,arg.split("."))
        path=folder/"mates.json" if j==99 else dest/f"query-{j}.json"
        obs=json.loads(path.read_bytes())["results"][i]
        taxon=obs["taxon"]["name"]
        # Restrict to the selected observation, including its last CC0 photo.
        for item in options(path,taxon,[i] if j==99 else None):
            if item["page"].split("/")[-1]!=str(obs["id"]) or not screen(item,seen,ids):continue
            data=get(dest/(item["key"]+".jpg"),item["url"],1300000)
            if not data or fingerprints({"sha:"+sha(data)}) & seen:break
            with Image.open(io.BytesIO(data)) as im:
                if im.format!="JPEG" or max(im.size)>1600 or im.getexif().get(274,1)!=1:break
                size=list(im.size)
            sig=signature(data)
            dist=min((a^b).bit_count() for old in known for a in old for b in sig)
            if dist<=7:break
            known.append(sig)
            seen.update(tokens(item))
            rows.append(dict(item,selection=arg,size=size,sha256=sha(data),distance=dist))
            print(len(rows)-1,arg,item["key"],dist,flush=True)
            break
    require(rows,"empty")
    name="webs.json" if sys.argv[2].startswith("99.") else "aggregation.json" if sys.argv[2:]==["17.0"] else "intake.json"
    with (dest/name).open("x") as f:json.dump(rows,f,indent=2)

if __name__=="__main__":collect()
