"""Validate decoded labels and split membership independently of model predictions."""
import json,sys
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
sys.path.insert(0,"Tools")
from silver_fit import bindings,sha
from bug_source_intake import tokens,inventory,fingerprints,identities,root
from check_spider_pair import signature
assert __debug__
here=Path(__file__).parent
read=lambda p:json.loads(p.read_bytes())
dest=root/here.name
b=read(here/"binding.json")
src=read(here.parent/"source-boundary794-20261219/source-tokens.json")["data"]
_,_,blind,_=inventory()
seen=set().union(*src.values(),*(fingerprints(identities(x)) for x in blind.values()),*(tokens(x) for x in bindings()))
counts=Counter()
original=read(dest/"expanded.json")
assert len(b["records"])==len(original)
codes=[]
members={}
zipfile=here/"labels.zip"
assert sha(zipfile.read_bytes())==b["labels_sha256"]
with ZipFile(zipfile) as z:
    assert len(z.namelist())==len(set(z.namelist()))
    paths=set(z.namelist())
    for row,r in zip(b["records"],original,strict=True):
        key=row["key"]
        assert all(row[k]==v for k,v in r.items())
        assert row["distance"]>7 and not tokens(row)&seen
        seen.update(tokens(row))
        assert sha((dest/(key+".jpg")).read_bytes())==row["sha256"]
        frame=(dest/"frames"/(key+".jpg")).read_bytes()
        assert sha(frame)==row["frame"]
        sig=signature(frame)
        assert all((x^y).bit_count()>7 for prev in codes for x in prev for y in sig)
        codes.append(sig)
        if row["status"]=="hold":
            assert "label" not in row
            counts["hold"]+=1
            continue
        path=row["side"]+"/labels/"+key+".txt"
        paths.remove(path)
        raw=z.read(path)
        assert sha(raw)==row["label_sha256"]
        cls,u,v,w,h=map(float,raw.split())
        assert cls in (0,1) and w>0 and h>0
        box=[round((u-w/2)*640),round((v-h/2)*480),round((u+w/2)*640),round((v+h/2)*480)]
        name=b["classes"][int(cls)]
        assert row["gt"]==[[name,box]]
        counts[row["side"]+"-"+name]+=1
        members[key]=row["side"]
    assert not paths
print(counts)
assert len(members)==len(set(members)) and len(codes)==len(set(x["group"] for x in original))


from score_six_boxes import score
from windows_statue_training_policy import digest
from silver_fit import save
run="contrast-20261221-r1"
logs=here.parent/run/"resources.json"
raw=root/"artifacts"/run/"report.json"
g=read(logs)
a=read(raw)
assert g["runId"]==run and g["guardStop"] is None and g["exitCode"]==0
assert g["runnerSha256"]==digest(here/"paired.py")==a["admission"]["runner_sha256"]
assert g["launcherSha256"]==digest(here/"run.ps1") and a["evaluator"]==digest(here/"contrast_eval.py")
assert a["plan_sha256"]==digest(here/"binding.json") and a["status"]=="DIAGNOSTIC_COMPLETED"
assert not a["training_started"] and not a["production_activated"]
assert a["replay"]==digest("Tools/compare_candidates_716.py")
truth={r["key"]:r for r in b["records"] if r["status"]!="hold"}
assert [m["tag"] for m in a["models"]]==["original","silver"]
for m in a["models"]:
    assert set(m["sets"])==set(members.values())
    for side,split in m["sets"].items():
        assert split["inputs"]==a["models"][0]["sets"][side]["inputs"]
        assert set(split["frames"])=={k for k,v in members.items() if v==side}
        half=[]
        for k,f in split["frames"].items():
            assert f["image"]==truth[k]["frame"]
            assert [[c,[round(v) for v in box]] for c,box in f["truth"]]==truth[k]["gt"]
            assert f["counts"]==score(names:=b["classes"],f["truth"],f["detections"])
            half.append(score(names,f["truth"],[x for x in f["detections"] if x[1]>=.5]))
        def totals(rows):
            return {c:{t:sum(r[c][t] for r in rows) for t in ("tp","fp","fn")} for c in names}
        assert totals([f["counts"] for f in split["frames"].values()])==split["classes"]
        split["at_half"]=totals(half)
        print(m["tag"],side,split["at_half"])
save(here/"evidence.json",json.dumps(dict(run=run,report=digest(raw),guard=digest(logs),
    models=a["models"],minSampleGiB=min(x["freeRAMGiB"] for x in g["samples"]),
    independent=False,production=False),indent=2).encode())
